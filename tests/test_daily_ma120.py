# tests/test_daily_ma120.py
import unittest
import os
import json
import tempfile
from unittest.mock import MagicMock
from strategy.base import SignalResult
from strategy.daily_ma120 import DailyMA120Strategy, StateManager


class TestStateManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.state_path = os.path.join(self.temp_dir, "state.json")

    def test_load_empty_state(self):
        """加载空状态文件"""
        manager = StateManager(self.state_path)
        state = manager.load()
        self.assertEqual(state, {"daily_ma120": {}, "last_run": ""})

    def test_save_and_load(self):
        """保存和加载状态"""
        manager = StateManager(self.state_path)
        manager.set_symbol_level("AAPL", 1, first_trigger_price=150.0)
        manager.save()

        manager2 = StateManager(self.state_path)
        state = manager2.load()
        self.assertEqual(state["daily_ma120"]["AAPL"]["level"], 1)
        self.assertEqual(state["daily_ma120"]["AAPL"]["first_trigger_price"], 150.0)

    def test_get_symbol_level_default(self):
        """获取不存在的标的级别"""
        manager = StateManager(self.state_path)
        manager.load()
        self.assertEqual(manager.get_symbol_level("MSFT"), 0)

    def test_set_symbol_level(self):
        """设置标的级别"""
        manager = StateManager(self.state_path)
        manager.load()
        manager.set_symbol_level("AAPL", 1, first_trigger_price=150.0)
        self.assertEqual(manager.get_symbol_level("AAPL"), 1)
        self.assertEqual(manager.get_first_trigger_price("AAPL"), 150.0)


class TestDailyMA120Strategy(unittest.TestCase):
    def _make_mock_source(self, ma120_value, current_price):
        """创建模拟数据源"""
        source = MagicMock()
        source.get_ma.return_value = ma120_value
        source.get_current_price.return_value = current_price
        return source

    def _make_symbols(self, count=1):
        """创建标的列表"""
        symbols = [
            {"symbol": "AAPL", "industry": "科技"},
            {"symbol": "JPM", "industry": "金融"},
            {"symbol": "KO", "industry": "食品"},
        ]
        return symbols[:count]

    def test_first_level_triggered(self):
        """第一级触发：价格低于MA120的15%"""
        source = self._make_mock_source(ma120_value=100.0, current_price=84.0)
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        strategy = DailyMA120Strategy(
            data_source=source,
            symbols=self._make_symbols(1),
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        results = strategy.check()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].signal_type, "buy")
        self.assertIn("MA120", results[0].message)

    def test_second_level_triggered(self):
        """第二级触发：从第一级触发价再跌20%"""
        source = self._make_mock_source(ma120_value=100.0, current_price=67.0)
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        # 先设置第一级已触发
        manager = StateManager(state_path)
        manager.load()
        manager.set_symbol_level("AAPL", 1, first_trigger_price=84.0)
        manager.save()

        strategy = DailyMA120Strategy(
            data_source=source,
            symbols=self._make_symbols(1),
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        results = strategy.check()
        self.assertEqual(results[0].signal_type, "add_position")

    def test_no_signal(self):
        """价格正常，无信号"""
        source = self._make_mock_source(ma120_value=100.0, current_price=95.0)
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        strategy = DailyMA120Strategy(
            data_source=source,
            symbols=self._make_symbols(1),
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        results = strategy.check()
        self.assertEqual(results[0].signal_type, "none")

    def test_multi_company_allocation(self):
        """多公司分配比例"""
        source = self._make_mock_source(ma120_value=100.0, current_price=84.0)
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        strategy = DailyMA120Strategy(
            data_source=source,
            symbols=self._make_symbols(2),
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        results = strategy.check()
        for r in results:
            if r.signal_type == "buy":
                self.assertEqual(r.details["invest_ratio"], "10%")

    def test_already_triggered_no_repeat(self):
        """已触发的级别不重复提醒"""
        source = self._make_mock_source(ma120_value=100.0, current_price=84.0)
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        manager = StateManager(state_path)
        manager.load()
        manager.set_symbol_level("AAPL", 1, first_trigger_price=84.0)
        manager.save()

        strategy = DailyMA120Strategy(
            data_source=source,
            symbols=self._make_symbols(1),
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        results = strategy.check()
        self.assertEqual(results[0].signal_type, "none")

    def test_level2_already_triggered(self):
        """第二级已触发，不再提醒"""
        source = self._make_mock_source(ma120_value=100.0, current_price=60.0)
        temp_dir = tempfile.mkdtemp()
        state_path = os.path.join(temp_dir, "state.json")
        manager = StateManager(state_path)
        manager.load()
        manager.set_symbol_level("AAPL", 2, first_trigger_price=84.0)
        manager.save()

        strategy = DailyMA120Strategy(
            data_source=source,
            symbols=self._make_symbols(1),
            first_buy_threshold=0.85,
            second_buy_drop=0.20,
            state_path=state_path
        )
        results = strategy.check()
        self.assertEqual(results[0].signal_type, "none")


if __name__ == "__main__":
    unittest.main()
