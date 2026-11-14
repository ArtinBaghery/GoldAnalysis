/* GoldAnalysis shared-candle pipeline.  No TradingView iframe scraping. */
import {TFS} from './analysis.mjs';
export function normalizeBridgePayload(raw,tf,nowSeconds=Math.floor(Date.now()/1000)) {
 if(!raw || raw.source!=='MT5'||raw.tf!==tf || raw.closed!==true ||raw.tradingEnabled!==false || !Array.isArray(raw.candles)) throw Error(`Invalid MT5 response for ${tf}`);
 if(!/^[A-Za-z0-9_.-]{2,35}$/.test(String(raw.symbol??'')))throw Error('Unrecognized market symbol');
 const valid=[];let prev=-1;for(const c of raw.candles){
  const t=Number(c.time),o=Number(c.open),h=Number(c.high),l=Number(c.low),close=Number(c.close);
  if(![t,o,h,l,close].every(Number.isFinite)||!Number.isInteger(t)||t<=prev||t<=0||o<=0||l<=0||h<Math.max(o,close,l)||l>Math.min(o,close,h)) throw Error(`Corrupted ${tf} candle data`);
  if(t+TFS[tf]>nowSeconds+60)throw Error(`Unfinished ${tf} candle in market feed`);
  valid.push({time:t,open:o,high:h,low:l,close});prev=t;
 }
 if(valid.length<30)throw Error(`Insufficient ${tf} candles`);
 return {tf,symbol:raw.symbol,bars:valid,generatedAt:raw.generatedAt||null,latest:valid.at(-1).time};
}
export function validateSameFeed(results){
 const by=Object.fromEntries(results.map(x=>[x.tf,x]));
 if(!['H4','H1','M15'].every(tf=>by[tf]))throw Error('Three timeframes are required');
 if(new Set(results.map(x=>x.symbol)).size!==1)throw Error('Mismatched broker symbols');
 const timestamps=results.map(x=>x.latest);
 if(Math.max(...timestamps)-Math.min(...timestamps)>TFS.H4*2)throw Error('Timeframes are not synchronized');
 return {symbol:results[0].symbol, frames:Object.fromEntries(results.map(x=>[x.tf,x.bars])),latest:Object.fromEntries(results.map(x=>[x.tf,x.latest]))};
}
export function isLocalBridgeUrl(value){try{const u=new URL(value);return u.protocol==='http:'&&['127.0.0.1','localhost'].includes(u.hostname)&&(!u.username&&!u.password)&&Number(u.port||80)>0&&u.pathname==='/'&&u.search===''&&u.hash==='';}catch{return false}}
export async function readBridge(base,{fetcher=fetch,nowSeconds=Math.floor(Date.now()/1000),signal}={}){
 if(!isLocalBridgeUrl(base))throw Error('For privacy, only local bridge URLs (localhost or 127.0.0.1) are accepted.');
 const url=base.replace(/\/$/,'');
 const results=await Promise.all(['H4','H1','M15'].map(async tf=>{
  const resp=await fetcher(`${url}/api/candles?tf=${tf}&count=750`,{cache:'no-store',signal,credentials:'omit',mode:'cors'});
  let payload;try{payload=await resp.json()}catch{throw Error('Invalid JSON from local MT5 bridge')}
  if(!resp.ok)throw Error(payload.error||`Bridge HTTP ${resp.status}`);
  return normalizeBridgePayload(payload,tf,nowSeconds);
 }));
 return validateSameFeed(results);
}
