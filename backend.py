from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Tradeify Bot Backend")

ACCOUNTS = [f"Account {i}" for i in range(1, 6)]

SETTINGS = {
    "max_risk_usd": 200,
    "daily_loss_limit_usd": 400,
    "max_consecutive_losses": 2,
    "minimum_reward_risk": 2,
    "markets": ["MNQ", "MYM", "MGC"],
    "disabled_markets": ["NQ"],
    "live_trading": False
}

class AccountSelection(BaseModel):
    account: str

@app.get("/")
def home():
    return {
        "name": "Tradeify Bot",
        "mode": "SIMULATION ONLY",
        "live_trading": False
    }

@app.get("/health")
def health():
    return {
        "backend": "online",
        "rithmic": "not connected",
        "market_data": "not connected"
    }

@app.get("/accounts")
def accounts():
    return ACCOUNTS

@app.post("/select-account")
def select_account(data: AccountSelection):
    if data.account not in ACCOUNTS:
        raise HTTPException(status_code=400, detail="Invalid account")
    return {
        "selected_account": data.account,
        "status": "Selected for simulation only"
    }

@app.get("/risk")
def risk():
    return SETTINGS

@app.get("/positions")
def positions():
    return {
        "status": "Not connected",
        "positions": []
    }

@app.get("/pnl")
def pnl():
    return {
        "status": "Not connected",
        "daily_pnl": None
    }
