# tests/test_yearly_ma5.py
import unittest
from unittest.mock import MagicMock
import pandas as pd
from strategy.base import SignalResult
from strategy.yearly_ma5 import YearlyMA5Strategy


class TestYearlyMA5Strategy(unittest.TestCase):
    def _make_mock_source(self, ma5_value, current_price, kline_data=None):
        """创建模拟数据源"""
        source = MagicMock()
        source.get_ma.return_value = ma5_value
        source.get_current_price.return_value = current_price
        if kline_data is not None:
            source.get_kline.return_value = kline_data
        return source

    def test_signal_triggered(self):
        """价格碰到MA5，触发买入信号"""
        source = self._make_mock_source(ma5_value=450.0, current_price=440.0)
        strategy = YearlyMA5Strategy(data_source=source, age=25, symbols=["SPY", "QQQ"])
        results = strategy.check()
        self.assertEqual(len(results), 2)
        for r in results:
            self.assertEqual(r.signal_type, "buy")
            self.assertIn("MA5", r.message)
            self.assertIn("25%", r.details["spy_ratio"])
            self.assertIn("75%", r.details["qqq_ratio"])

    def test_signal_not_triggered(self):
        """价格未碰到MA5，无信号"""
        source = self._make_mock_source(ma5_value=400.0, current_price=450.0)
        strategy = YearlyMA5Strategy(data_source=source, age=30, symbols=["SPY", "QQQ"])
        results = strategy.check()
        self.assertEqual(len(results), 2)
        for r in results:
            self.assertEqual(r.signal_type, "none")

    def test_age_ratio(self):
        """年龄比例计算"""
        source = self._make_mock_source(ma5_value=450.0, current_price=440.0)
        strategy = YearlyMA5Strategy(data_source=source, age=30, symbols=["SPY", "QQQ"])
        results = strategy.check()
        for r in results:
            if r.signal_type == "buy":
                self.assertEqual(r.details["spy_ratio"], "30%")
                self.assertEqual(r.details["qqq_ratio"], "70%")

    def test_signal_result_format(self):
        """信号结果格式"""
        source = self._make_mock_source(ma5_value=450.0, current_price=440.0)
        strategy = YearlyMA5Strategy(data_source=source, age=20, symbols=["SPY"])
        results = strategy.check()
        r = results[0]
        self.assertEqual(r.strategy_name, "yearly_ma5")
        self.assertEqual(r.symbol, "SPY")
        self.assertIn("ma5", r.details)
        self.assertIn("current_price", r.details)
        self.assertIn("deviation", r.details)


if __name__ == "__main__":
    unittest.main()
