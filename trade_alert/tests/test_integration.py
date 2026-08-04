# tests/test_integration.py
import unittest
import os
import tempfile
from unittest.mock import patch, MagicMock
from config import AppConfig
from data.yfinance_source import YFinanceSource
from strategy.yearly_ma5 import YearlyMA5Strategy
from strategy.daily_ma120 import DailyMA120Strategy, StateManager


class TestIntegration(unittest.TestCase):
    """集成测试：验证完整流程"""

    def test_full_flow_with_mock_data(self):
        """模拟完整流程"""
        # 创建模拟数据源
        source = MagicMock()

        # SPY: 年K碰到MA5
        source.get_ma.side_effect = lambda s, **kw: 450.0 if s == "SPY" else (400.0 if s == "QQQ" else 100.0)
        source.get_current_price.side_effect = lambda s: 440.0 if s == "SPY" else (390.0 if s == "QQQ" else 84.0)

        # 策略1
        yearly = YearlyMA5Strategy(data_source=source, age=25, symbols=["SPY", "QQQ"])
        yearly_results = yearly.check()
        self.assertTrue(any(r.signal_type == "buy" for r in yearly_results))

        # 策略2
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        daily = DailyMA120Strategy(
            data_source=source,
            symbols=[{"symbol": "AAPL", "industry": "科技"}],
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        daily_results = daily.check()
        self.assertTrue(any(r.signal_type == "buy" for r in daily_results))

    def test_config_to_strategy(self):
        """从配置到策略的完整链路"""
        temp_dir = tempfile.mkdtemp()
        config_path = os.path.join(temp_dir, "config.yaml")
        import yaml
        with open(config_path, "w") as f:
            yaml.dump({
                "age": 30,
                "check_mode": "close",
                "yearly_ma5": {"symbols": ["SPY", "QQQ"]},
                "daily_ma120": {
                    "symbols": [{"symbol": "AAPL", "industry": "科技"}],
                    "first_buy_threshold": 0.85,
                    "second_buy_drop": 0.20
                },
                "push_channels": ["pushdeer"]
            }, f)

        config = AppConfig(config_path=config_path)
        self.assertEqual(config.age, 30)
        self.assertEqual(config.yearly_ma5_symbols, ["SPY", "QQQ"])
        self.assertEqual(len(config.daily_ma120_symbols), 1)


if __name__ == "__main__":
    unittest.main()
