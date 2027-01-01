"""
Tradeify paper-trading risk engine.
SIMULATION ONLY: no broker connection, no live orders, no market-data feed.
"""
from dataclasses import dataclass, asdict
import json
from typing import Optional

@dataclass
class Config:
    max_risk_usd: float = 200.0
    daily_loss_limit_usd: float = 400.0
    max_consecutive_losses: int = 2
    min_reward_risk: float = 2.0
    max_contracts: dict = None

    def __post_init__(self):
        if self.max_contracts is None:
            self.max_contracts = {"MNQ": 4, "MYM": 1, "MGC": 2}

# Approximate contract point values for sizing. Confirm against current exchange specs
# and broker symbol definitions before any real use.
POINT_VALUE_USD = {"MNQ": 2.0, "MYM": 0.50, "MGC": 10.0}

@dataclass
class TradePlan:
    symbol: str
    direction: str
    entry: float
    stop: float
    target: float
    contracts: int
    risk_usd: float
    reward_usd: float

class PaperRiskEngine:
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.realized_pnl = 0.0
        self.consecutive_losses = 0
        self.trading_halted = False
        self.trades = []

    def status(self):
        return {
            "mode": "PAPER_ONLY",
            "realized_pnl": round(self.realized_pnl, 2),
            "daily_loss_limit_remaining": round(
                max(0.0, self.config.daily_loss_limit_usd + self.realized_pnl), 2
            ),
            "consecutive_losses": self.consecutive_losses,
            "trading_halted": self.trading_halted,
            "trades": len(self.trades),
        }

    def plan_trade(self, symbol, direction, entry, stop, reward_risk=None):
        symbol = symbol.upper()
        direction = direction.upper()
        if self.trading_halted:
            raise ValueError("Trading halted by risk controls.")
        if symbol not in POINT_VALUE_USD:
            raise ValueError("Only MNQ, MYM and MGC are enabled. NQ is excluded.")
        if direction not in ("BUY", "SELL"):
            raise ValueError("Direction must be BUY or SELL.")
        if not all(isinstance(x, (int, float)) for x in (entry, stop)):
            raise ValueError("Entry and stop must be numeric.")
        distance = abs(float(entry) - float(stop))
        if distance <= 0:
            raise ValueError("Stop distance must be greater than zero.")
        rr = reward_risk or self.config.min_reward_risk
        if rr < self.config.min_reward_risk:
            raise ValueError("Reward/risk is below the configured minimum.")
        risk_per_contract = distance * POINT_VALUE_USD[symbol]
        contracts = min(
            int(self.config.max_risk_usd // risk_per_contract),
            self.config.max_contracts[symbol]
        )
        if contracts < 1:
            raise ValueError("Skipped: one contract would exceed the $200 risk cap.")
        risk = risk_per_contract * contracts
        target_distance = distance * rr
        target = float(entry) + target_distance if direction == "BUY" else float(entry) - target_distance
        reward = target_distance * POINT_VALUE_USD[symbol] * contracts
        return TradePlan(symbol, direction, float(entry), float(stop), target,
                         contracts, round(risk, 2), round(reward, 2))

    def record_closed_trade(self, pnl_usd):
        if self.trading_halted:
            raise ValueError("Trading is halted.")
        pnl_usd = float(pnl_usd)
        self.realized_pnl += pnl_usd
        if pnl_usd < 0:
            self.consecutive_losses += 1
        elif pnl_usd > 0:
            self.consecutive_losses = 0
        self.trades.append({"pnl_usd": round(pnl_usd, 2)})
        if self.realized_pnl <= -self.config.daily_loss_limit_usd:
            self.trading_halted = True
        if self.consecutive_losses >= self.config.max_consecutive_losses:
            self.trading_halted = True
        return self.status()

    def reset_new_paper_day(self):
        self.realized_pnl = 0.0
        self.consecutive_losses = 0
        self.trading_halted = False
        self.trades = []

if __name__ == "__main__":
    bot = PaperRiskEngine()
    print("Tradeify paper engine — simulation only")
    print(json.dumps(bot.status(), indent=2))
    examples = [
        ("MNQ", "BUY", 20000, 19980),
        ("MYM", "SELL", 42000, 42040),
        ("MGC", "BUY", 2700, 2690),
        ("NQ", "BUY", 20000, 19980),
    ]
    for args in examples:
        try:
            plan = bot.plan_trade(*args)
            print(asdict(plan))
        except ValueError as e:
            print(f"{args[0]}: {e}")
