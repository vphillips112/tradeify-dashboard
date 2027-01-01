import unittest
from paper_engine import PaperRiskEngine

class TestPaperRiskEngine(unittest.TestCase):
    def setUp(self):
        self.bot = PaperRiskEngine()

    def test_mnq_size_and_risk_cap(self):
        plan = self.bot.plan_trade("MNQ", "BUY", 20000, 19980)
        self.assertLessEqual(plan.risk_usd, 200)
        self.assertLessEqual(plan.contracts, 4)

    def test_nq_is_rejected(self):
        with self.assertRaises(ValueError):
            self.bot.plan_trade("NQ", "BUY", 20000, 19980)

    def test_skip_if_one_contract_too_risky(self):
        with self.assertRaises(ValueError):
            self.bot.plan_trade("MGC", "BUY", 2700, 2670)

    def test_halt_after_two_losses(self):
        self.bot.record_closed_trade(-50)
        status = self.bot.record_closed_trade(-50)
        self.assertTrue(status["trading_halted"])

    def test_halt_at_daily_limit(self):
        status = self.bot.record_closed_trade(-400)
        self.assertTrue(status["trading_halted"])

if __name__ == "__main__":
    unittest.main()
