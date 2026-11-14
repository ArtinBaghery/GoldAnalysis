"""GoldAnalysis read-only local OHLC bridge.

Runs only on the user's own Windows PC and only listens on 127.0.0.1.
No account credentials and no trading/order endpoints. Not intended for cloud hosting.
"""
from __future__ import annotations

import json
import os
import re
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = '127.0.0.1'
PORT = int(os.getenv('GA_BRIDGE_PORT', '8765'))
DEFAULT_SYMBOL = os.getenv('GA_MT5_SYMBOL', 'XAUUSD').strip()
ALLOWED_ORIGINS = {
    'https://artinbaghery.github.io',
    'http://localhost:8000', 'http://127.0.0.1:8000',
    'http://localhost:5500', 'http://127.0.0.1:5500',
    'http://localhost:5173', 'http://127.0.0.1:5173',
}
ALLOWED_ORIGINS.update(x.strip().rstrip('/') for x in os.getenv('GA_EXTRA_ORIGINS','').split(',') if x.strip())
LOCK = threading.Lock()


def validate_bars(rows, tf_seconds, now=None):
    """Filter malformed/unclosed candles. Accept MT5 numpy structured records or dicts."""
    now = int(now if now is not None else time.time())
    out = []
    for row in rows:
        try:
            t = int(row['time'])
            o, h, l, c = [float(row[k]) for k in ('open', 'high', 'low', 'close')]
            if t <= 0 or t + tf_seconds > now + 1:
                continue
            if not all(map(lambda p: 0 < p < 1e9 and p == p, (o,h,l,c))):
                continue
            if h < max(o,l,c) or l > min(o,h,c):
                continue
            out.append({'time':t,'open':o,'high':h,'low':l,'close':c})
        except (KeyError, ValueError, TypeError, OverflowError, IndexError):
            continue
    out.sort(key=lambda b:b['time'])
    clean = []
    for bar in out:
        if clean and bar['time'] <= clean[-1]['time']:
            continue
        clean.append(bar)
    return clean


def read_mt5(tf, count):
    try:
        import MetaTrader5 as mt5
    except ImportError as exc:
        raise RuntimeError('MetaTrader5 Python package missing. Run: py -3 -m pip install MetaTrader5') from exc
    secs = {'H4':14400,'H1':3600,'M15':900}
    names = {'H4':'TIMEFRAME_H4','H1':'TIMEFRAME_H1','M15':'TIMEFRAME_M15'}
    if tf not in secs:
        raise ValueError('Unsupported timeframe')
    with LOCK:
        if not mt5.initialize():
            raise RuntimeError('Cannot connect to local MetaTrader 5 terminal. Open and log into MT5 first.')
        try:
            info = mt5.symbol_info(DEFAULT_SYMBOL)
            if info is None:
                raise RuntimeError(f'Symbol {DEFAULT_SYMBOL} not found. Configure GA_MT5_SYMBOL to the broker instrument.')
            if not mt5.symbol_select(DEFAULT_SYMBOL, True):
                raise RuntimeError(f'Could not select {DEFAULT_SYMBOL} in Market Watch.')
            # start_pos=1 excludes the actively forming candle (bar zero).
            raw = mt5.copy_rates_from_pos(DEFAULT_SYMBOL, getattr(mt5,names[tf]), 1, count)
            if raw is None or len(raw)<30:
                raise RuntimeError('Broker returned insufficient historical candles; check MT5 history and Max bars in chart.')
            bars = validate_bars(raw, secs[tf])
            if len(bars)<30:
                raise RuntimeError('No sufficient valid CLOSED candles in MT5 history.')
            return bars
        finally:
            # No orders, account reads, or credential handling anywhere in this bridge.
            mt5.shutdown()


class Handler(BaseHTTPRequestHandler):
    server_version = 'GoldAnalysisReadOnly/1.0'
    def log_message(self, fmt, *args):
        sys.stderr.write('[GA MT5 Bridge] '+fmt%args+'\n')
    def _origin_ok(self):
        o = self.headers.get('Origin','').rstrip('/')
        return not o or o.lower() in ALLOWED_ORIGINS
    def _headers(self, status, content_type='application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type',content_type)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        origin = self.headers.get('Origin','').rstrip('/')
        if origin and origin.lower() in ALLOWED_ORIGINS:
            self.send_header('Access-Control-Allow-Origin',origin)
            self.send_header('Vary','Origin')
            self.send_header('Access-Control-Allow-Methods','GET, OPTIONS')
            self.send_header('Access-Control-Allow-Headers','Content-Type')
            self.send_header('Access-Control-Allow-Private-Network','true')
        self.end_headers()
    def _json(self, status, data):
        raw = json.dumps(data,allow_nan=False,separators=(',',':')).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        origin = self.headers.get('Origin','').rstrip('/')
        if origin and origin.lower() in ALLOWED_ORIGINS:
            self.send_header('Access-Control-Allow-Origin',origin)
            self.send_header('Vary','Origin')
            self.send_header('Access-Control-Allow-Methods','GET, OPTIONS')
            self.send_header('Access-Control-Allow-Headers','Content-Type')
            self.send_header('Access-Control-Allow-Private-Network','true')
        self.end_headers()
        self.wfile.write(raw)
    def do_OPTIONS(self):
        if not self._origin_ok():
            return self._json(403, {'error':'Origin not allowed'})
        self._headers(204)
    def do_GET(self):
        if not self._origin_ok():
            return self._json(403, {'error':'Origin not allowed'})
        path = urlparse(self.path)
        if path.path == '/health':
            return self._json(200, {'status':'ready','service':'GoldAnalysis read-only OHLC bridge','symbol':DEFAULT_SYMBOL,'time':datetime.now(timezone.utc).isoformat(),'tradingEnabled':False})
        if path.path != '/api/candles':
            return self._json(404, {'error':'Not found'})
        args = parse_qs(path.query)
        tf = (args.get('tf') or [''])[0].upper()
        if tf not in ('H4','H1','M15'):
            return self._json(400, {'error':'tf must be H4, H1, or M15'})
        try:
            count = max(60,min(1500,int((args.get('count') or ['750'])[0])))
        except ValueError:
            return self._json(400, {'error':'Bad count'})
        try:
            candles = read_mt5(tf,count)
            return self._json(200,{'source':'MT5','symbol':DEFAULT_SYMBOL,'tf':tf,'closed':True,'candles':candles,'generatedAt':datetime.now(timezone.utc).isoformat(),'tradingEnabled':False})
        except Exception as ex:
            self.log_message('MT5 error %s',str(ex))
            return self._json(503, {'error':str(ex)})

if __name__=='__main__':
    if sys.platform!='win32':
        print('NOTE: MT5 Python integration requires the MetaTrader 5 Windows terminal. Bridge can be unit-tested elsewhere.')
    print(f'GoldAnalysis local MT5 bridge: http://{HOST}:{PORT} (GET-only; no trades)')
    print('MT5 symbol:',DEFAULT_SYMBOL,'| Allowed site origins:',', '.join(sorted(ALLOWED_ORIGINS)))
    print('Keep this terminal open while viewing GoldAnalysis web. Ctrl+C to stop.')
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
