import os
import logging
from typing import Dict, List, Optional
import yaml
from logging_config import init_logger
from common import LogEmoji

logger = init_logger()

DEFAULT_CONFIG = {
    "age": 30,
    "check_mode": "close",
    "intraday_interval": 60,
    "yearly_ma5": {
        "symbols": ["SPY", "QQQ"]
    },
    "daily_ma120": {
        "symbols": [
            {"symbol": "AAPL", "industry": "科技"},
            {"symbol": "JPM", "industry": "金融"},
            {"symbol": "KO", "industry": "食品"},
            {"symbol": "XOM", "industry": "能源"},
            {"symbol": "JNJ", "industry": "医疗"},
        ],
        "first_buy_threshold": 0.85,
        "second_buy_drop": 0.20
    },
    "push_channels": ["pushdeer"]
}


class AppConfig:
    """应用配置"""

    def __init__(self, config_path: str = None):
        self.age: int = DEFAULT_CONFIG["age"]
        self.check_mode: str = DEFAULT_CONFIG["check_mode"]
        self.intraday_interval: int = DEFAULT_CONFIG["intraday_interval"]
        self.yearly_ma5_symbols: List[str] = DEFAULT_CONFIG["yearly_ma5"]["symbols"]
        self.daily_ma120_symbols: list = DEFAULT_CONFIG["daily_ma120"]["symbols"]
        self.daily_ma120_first_buy_threshold: float = DEFAULT_CONFIG["daily_ma120"]["first_buy_threshold"]
        self.daily_ma120_second_buy_drop: float = DEFAULT_CONFIG["daily_ma120"]["second_buy_drop"]
        self.push_channels_raw: List[str] = DEFAULT_CONFIG["push_channels"]
        self.push_channels: Dict[str, str] = {}

        if config_path and os.path.exists(config_path):
            self._load_yaml(config_path)
        else:
            # 尝试默认路径
            default_path = os.path.join(os.path.dirname(__file__), "config.yaml")
            if os.path.exists(default_path):
                self._load_yaml(default_path)

        self._load_env()

    def _load_yaml(self, config_path: str) -> None:
        """从 YAML 文件加载配置"""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            if not data:
                return

            self.age = data.get("age", self.age)
            self.check_mode = data.get("check_mode", self.check_mode)
            self.intraday_interval = data.get("intraday_interval", self.intraday_interval)

            yearly_ma5 = data.get("yearly_ma5", {})
            self.yearly_ma5_symbols = yearly_ma5.get("symbols", self.yearly_ma5_symbols)

            daily_ma120 = data.get("daily_ma120", {})
            self.daily_ma120_symbols = daily_ma120.get("symbols", self.daily_ma120_symbols)
            self.daily_ma120_first_buy_threshold = daily_ma120.get("first_buy_threshold", self.daily_ma120_first_buy_threshold)
            self.daily_ma120_second_buy_drop = daily_ma120.get("second_buy_drop", self.daily_ma120_second_buy_drop)

            self.push_channels_raw = data.get("push_channels", self.push_channels_raw)

            logger.info(f"{LogEmoji.SUCCESS} 配置文件加载成功: {config_path}")
        except Exception as e:
            logger.error(f"{LogEmoji.ERROR} 加载配置文件失败: {e}")

    def _load_env(self) -> None:
        """从环境变量加载推送密钥"""
        env_mapping = {
            "pushdeer": "PUSHDEER_SENDKEY",
            "bark": "BARK_KEY",
            "serverchan": "SERVERCHAN_KEY",
        }

        for channel, env_key in env_mapping.items():
            if channel in self.push_channels_raw:
                value = os.environ.get(env_key, "")
                if value:
                    self.push_channels[channel] = value
                    logger.info(f"{LogEmoji.INFO} 推送渠道 {channel} 已配置。")
                else:
                    logger.warning(f"{LogEmoji.WARNING} 推送渠道 {channel} 的环境变量 {env_key} 未设置。")

        logger.info(f"{LogEmoji.INFO} 共配置了 {len(self.push_channels)} 个推送渠道。")
