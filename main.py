from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import requests

app = FastAPI(title="Currency Converter API")

# Allow frontend apps to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

EXCHANGE_API = "https://open.er-api.com/v6/latest/USD"  # Base currency = USD


# Pydantic model for request body
class ConversionRequest(BaseModel):
    from_currency: str = Field(..., description="Source currency code, e.g., PKR")
    to_currency: str = Field(..., description="Target currency code, e.g., EUR")
    amount: float = Field(..., gt=0, description="Amount to convert")


# Endpoint: POST /convert
@app.post("/convert")
def convert_currency(payload: ConversionRequest):
    """
    Convert amount from one currency to another using exchange rates from open.er-api.com.
    """

    # Fetch latest rates (base = USD)
    response = requests.get(EXCHANGE_API)
    data = response.json()

    if data.get("result") != "success":
        raise HTTPException(status_code=500, detail="Failed to fetch exchange rates.")

    rates = data.get("rates", {})

    from_currency = payload.from_currency.upper()
    to_currency = payload.to_currency.upper()
    amount = payload.amount

    if from_currency not in rates or to_currency not in rates:
        raise HTTPException(status_code=400, detail="Invalid currency code provided.")

    # Conversion logic
    usd_to_from = rates[from_currency]
    usd_to_to = rates[to_currency]

    # 1 unit of from_currency in to_currency
    conversion_rate = usd_to_to / usd_to_from
    converted_amount = amount * conversion_rate

    return {
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": amount,
        "converted_amount": round(converted_amount, 4),
        "conversion_rate": round(conversion_rate, 6),
    }
