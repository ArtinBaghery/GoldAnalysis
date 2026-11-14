# GoldAnalysis · Synchronized Charts and Structure Analysis

This edition solves the chart/analysis split: the three primary H4/H1/M15 charts render the **same OHLC arrays** that the Structure Lab analyzes. It does not scrape TradingView chart pixels or iframe internals. TradingView reference widgets remain independently available for visual comparison, not machine analysis.

## Windows: one-click local start

1. Install Python 3.11/3.12 and the Windows MetaTrader 5 desktop terminal.
2. Open MT5, sign into your own broker/demo account and enable your gold symbol in Market Watch.
3. Double-click `start_all_windows.bat` from the extracted project. It runs a local website at `http://127.0.0.1:8000` and a read-only bridge at `http://127.0.0.1:8765`.
4. Click **Connect MT5**. If using public GitHub Pages, grant the browser loopback/local network permission if prompted; a public site does not silently initiate this permission on page load. Three timeframes are fetched from your terminal's closed candles and refreshed every 30 seconds if the option is checked.
5. The displayed live charts and Structure Lab now share those exact candles. Use the on-chart **Inspect zones** action for the explanation and Zone Radar.

If the broker uses a suffix, set the `GA_MT5_SYMBOL` environment variable to e.g. `XAUUSDm` before starting the bridge.

## Static GitHub Pages

Upload this folder's files to a public GitHub repository root and enable GitHub Pages on `main/(root)`. GitHub Pages only hosts the HTML/CSS/JS; it cannot execute the MT5 Python bridge. To analyze real-time MT5 candles, the bridge must run locally on the **same Windows computer** as the browser. Browser local-network access restrictions may require using the local-hosted site via `start_all_windows.bat` instead of public Pages.

## Other sources

The Structure Lab can import H4, H1 and M15 OHLC CSV. Any uploaded CSV is also displayed in the main synchronized charts. The synthetic demo is deliberately labelled and is not a current market quote.

## Safety / limitations

- No broker account details, passwords or API keys are collected.
- `mt5_bridge.py` listens on loopback only, allows GET requests for market candles, excludes the active bar, and never places trades or reads account details.
- A browser validation layer rejects malformed/incomplete candles, inconsistent symbols and badly mismatched timeframes.
- On disconnection, the previous chart is marked stale rather than presented as live.
- The analysis uses deterministic, explainable structural heuristics (closed-candle BOS, displacement-linked three-candle FVG, last compression OB, zone status). Zone ranking is not a win probability.
- All trades are made manually by the user. Patterns do not guarantee future price movements.
- MT5 live connectivity with your own broker and hosted TradingView widget loading have not been tested in this build environment.

## Tests

`node --test tests/*.mjs`

`python -m unittest discover -s tests -p 'test_bridge.py' -v`
