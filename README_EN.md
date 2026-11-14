# GoldAnalysis | GitHub Pages Web Edition

A public static research dashboard with independent TradingView gold charts (H4/H1/M15) and local OHLC/CSV market-structure analysis. No API key, password, payment, or trade execution.

## Capabilities and constraints

- Live charts are third-party TradingView widgets (`OANDA:XAUUSD`), **display only**. They do not supply raw candles to the built-in research engine.
- Structure Lab imports separate H4, H1, and M15 CSV files in your own browser, charts them locally and identifies **BOS-confirmed** three-candle FVGs and compression-based OBs. Zone status and visual priority are provided; the number is **not a winning probability**.
- News buttons link to external news sources; they do not fetch or automatically interpret headlines.
- Offline synthetic example is explicitly labeled `SYNTHETIC DEMO` and must never be confused with live market data.
- The site is read-only and does not trade or connect to your TradingView account.
- GitHub Pages cannot run the Python/MetaTrader 5 service from GoldAnalysis Desktop.

## Publish

1. Create a new **public** repository named `GoldAnalysis`: https://github.com/new?name=GoldAnalysis
2. Upload the **contents** of this ZIP at the repository root; `index.html` must be at the root, with `app.mjs`, `analysis.mjs`, `styles.css`, `assets/`, and `.nojekyll`.
3. Go to **Settings → Pages → Deploy from a branch → main → /(root) → Save**.
4. When deployment succeeds, the expected URL for the current GitHub username is `https://ArtinBaghery.github.io/GoldAnalysis/`. That URL is not live until the repository exists and Pages is configured.

To test locally run `python -m http.server 8000` in this folder and browse `http://localhost:8000`. `file://` may block ES-module imports.

CSV columns: `time,open,high,low,close`, with ISO-8601 UTC timestamps or numeric Unix timestamps; MT5 date/time tab-delimited files are also supported. Supply 30+ complete candles for each timeframe. No live quotes or news predictions are fabricated.

Automated structural tests: `node --test tests/engine.test.mjs`.
