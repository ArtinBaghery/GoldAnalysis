import test from 'node:test';import assert from 'node:assert/strict';
import {normalizeBridgePayload,validateSameFeed,isLocalBridgeUrl,readBridge} from '../market-feed.mjs';
import {TFS} from '../analysis.mjs';
const now=Math.floor(Date.UTC(2026,10,14,11,0)/1000);
function make(tf){const secs=TFS[tf],end=Math.floor(now/secs)*secs-secs;const candles=Array.from({length:90},(_,i)=>({time:end-(89-i)*secs,open:4200+i,high:4204+i,low:4198+i,close:4202+i}));return {source:'MT5',symbol:'XAUUSD',tf,closed:true,tradingEnabled:false,generatedAt:new Date(now*1000).toISOString(),candles};}
test('same feed can power both visible chart and analysis without changing candles',()=>{const frames=validateSameFeed(['H4','H1','M15'].map(tf=>normalizeBridgePayload(make(tf),tf,now)));assert.equal(frames.frames.H4.length,90);assert.equal(frames.frames.H4.at(-1).close,4289+2);});
test('never consume an unfinished candle',()=>{const x=make('H1');x.candles.at(-1).time=now-100;assert.throws(()=>normalizeBridgePayload(x,'H1',now),/Unfinished/)});
test('reject mismatched broker symbols',()=>{const a=['H4','H1','M15'].map(tf=>normalizeBridgePayload(make(tf),tf,now));a[1].symbol='XAUUSDm';assert.throws(()=>validateSameFeed(a),/Mismatched/)});
test('reject invalid localhost endpoints',()=>{assert.equal(isLocalBridgeUrl('http://127.0.0.1:8765'),true);assert.equal(isLocalBridgeUrl('https://evil.example'),false);assert.equal(isLocalBridgeUrl('http://localhost:8765/secret'),false)});
test('readBridge validates three HTTP payloads',async()=>{const fetcher=async url=>({ok:true,json:async()=>make(new URL(url).searchParams.get('tf'))});const result=await readBridge('http://127.0.0.1:8765',{fetcher,nowSeconds:now});assert.equal(result.symbol,'XAUUSD');assert.equal(Object.keys(result.frames).length,3)});
