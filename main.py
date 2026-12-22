from datetime import datetime, timezone
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AURUM AI API", version="0.1.0")

# During development, allow the GitHub Pages frontend.
# In production, replace "*" with your exact frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

GOLD_URL = "https://api.gold-api.com/price/XAU"
FX_URL = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=IDR"
TROY_OUNCE_GRAMS = 31.1034768


def find_number(data: dict[str, Any], candidates: tuple[str, ...]) -> float | None:
    for key in candidates:
        value = data.get(key)
        if isinstance(value, (int, float)) and value > 0:
            return float(value)
    return None


@app.get("/")
def root():
    return {
        "app": "AURUM AI",
        "status": "online",
        "message": "Gold intelligence API foundation",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/market")
async def market():
    result = {
        "as_of": datetime.now(timezone.utc).isoformat(),
        "gold_usd_per_troy_ounce": None,
        "usd_idr": None,
        "estimated_idr_per_gram": None,
        "sources": {
            "gold": {"status": "unavailable", "provider": "Gold API"},
            "fx": {"status": "unavailable", "provider": "Frankfurter"},
        },
        "notes": [
            "Estimasi IDR/gram adalah konversi spot, bukan harga jual Antam/UBS/Pegadaian.",
            "Kurs Frankfurter adalah kurs referensi, bukan kuotasi transaksi real-time.",
        ],
    }

    timeout = httpx.Timeout(12.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        # Fetch independently so one provider failure does not hide the other.
        try:
            gold_response = await client.get(GOLD_URL)
            gold_response.raise_for_status()
            gold_data = gold_response.json()
            gold_price = find_number(
                gold_data,
                ("price", "ask", "mid", "value", "last")
            )
            if gold_price is None:
                raise ValueError("Format harga emas dari provider tidak dikenali.")
            result["gold_usd_per_troy_ounce"] = gold_price
            result["sources"]["gold"]["status"] = "ok"
            result["sources"]["gold"]["provider_timestamp"] = (
                gold_data.get("updatedAt")
                or gold_data.get("timestamp")
                or gold_data.get("date")
            )
        except Exception as exc:
            result["sources"]["gold"]["error"] = str(exc)

        try:
            fx_response = await client.get(FX_URL)
            fx_response.raise_for_status()
            fx_data = fx_response.json()
            usd_idr = (fx_data.get("rates") or {}).get("IDR")
            if not isinstance(usd_idr, (int, float)) or usd_idr <= 0:
                raise ValueError("Kurs USD/IDR tidak ditemukan pada respons provider.")
            result["usd_idr"] = float(usd_idr)
            result["sources"]["fx"]["status"] = "ok"
            result["sources"]["fx"]["provider_date"] = fx_data.get("date")
        except Exception as exc:
            result["sources"]["fx"]["error"] = str(exc)

    if result["gold_usd_per_troy_ounce"] is not None and result["usd_idr"] is not None:
        result["estimated_idr_per_gram"] = (
            result["gold_usd_per_troy_ounce"] * result["usd_idr"] / TROY_OUNCE_GRAMS
        )

    if result["gold_usd_per_troy_ounce"] is None and result["usd_idr"] is None:
        raise HTTPException(status_code=502, detail=result)

    return result
