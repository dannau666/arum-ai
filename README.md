# AURUM AI

Gold intelligence platform — Phase 1 foundation.

## Structure
- `/index.html`, `/style.css`, `/app.js`: GitHub Pages frontend
- `/backend/`: FastAPI market-data service

## Run backend locally
Requires Python 3.10+.

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

API endpoints:
- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/api/market`
- `http://127.0.0.1:8000/docs`

## Frontend configuration
The frontend is ready for GitHub Pages. After deploying the backend, edit
`API_BASE` near the top of `app.js` and replace the local URL with your backend
URL, for example `https://your-service.onrender.com`.

## Calculation and limitations
The IDR/gram estimate is:
`XAU_USD_per_troy_ounce * USDIDR / 31.1034768`

This is a theoretical spot conversion, not a retail quote for Antam, UBS, or
Pegadaian. The FX source is a reference rate, not a live transaction quote.
Forecasts are intentionally not displayed until we have sufficient validated
historical data and out-of-sample testing.
