# tests/test_config.py
import unittest
import os
import tempfile
import yaml
from config import AppConfig


class TestAppConfig(unittest.TestCase):
    def setUp(self):
        """创建临时 config.yaml"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "config.yaml")
        config_data = {
            "age": 25,
            "check_mode": "intraday",
            "intraday_interval": 30,
            "yearly_ma5": {
                "symbols": ["SPY", "QQQ"]
            },
            "daily_ma120": {
                "symbols": [
                    {"symbol": "AAPL", "industry": "科技"},
                    {"symbol": "JPM", "industry": "金融"}
                ],
                "first_buy_threshold": 0.85,
                "second_buy_drop": 0.20
            },
            "push_channels": ["pushdeer", "bark"]
        }
        with open(self.config_path, "w") as f:
            yaml.dump(config_data, f)

    def test_load_config_from_yaml(self):
        """从 YAML 文件加载配置"""
        config = AppConfig(config_path=self.config_path)
        self.assertEqual(config.age, 25)
        self.assertEqual(config.check_mode, "intraday")
        self.assertEqual(config.intraday_interval, 30)
        self.assertEqual(config.yearly_ma5_symbols, ["SPY", "QQQ"])
        self.assertEqual(len(config.daily_ma120_symbols), 2)
        self.assertEqual(config.daily_ma120_symbols[0]["symbol"], "AAPL")
        self.assertEqual(config.daily_ma120_first_buy_threshold, 0.85)
        self.assertEqual(config.daily_ma120_second_buy_drop, 0.20)

    def test_load_push_channels_from_env(self):
        """从环境变量加载推送密钥"""
        os.environ["PUSHDEER_SENDKEY"] = "test_pushdeer_key"
        os.environ["BARK_KEY"] = "https://api.day.app/test_bark"
        try:
            config = AppConfig(config_path=self.config_path)
            self.assertIn("pushdeer", config.push_channels)
            self.assertEqual(config.push_channels["pushdeer"], "test_pushdeer_key")
            self.assertIn("bark", config.push_channels)
        finally:
            del os.environ["PUSHDEER_SENDKEY"]
            del os.environ["BARK_KEY"]

    def test_default_values(self):
        """默认值"""
        config_data = {"age": 30}
        minimal_path = os.path.join(self.temp_dir, "minimal.yaml")
        with open(minimal_path, "w") as f:
            yaml.dump(config_data, f)
        config = AppConfig(config_path=minimal_path)
        self.assertEqual(config.check_mode, "close")
        self.assertEqual(config.intraday_interval, 60)
        self.assertEqual(config.yearly_ma5_symbols, ["SPY", "QQQ"])
        self.assertEqual(config.daily_ma120_first_buy_threshold, 0.85)
        self.assertEqual(config.daily_ma120_second_buy_drop, 0.20)

    def test_age_ratio(self):
        """年龄比例计算"""
        config = AppConfig(config_path=self.config_path)
        self.assertEqual(config.age, 25)
        spy_ratio = config.age / 100
        qqq_ratio = 1 - spy_ratio
        self.assertAlmostEqual(spy_ratio, 0.25)
        self.assertAlmostEqual(qqq_ratio, 0.75)


if __name__ == "__main__":
    unittest.main()
