import logging
import time
from typing import Optional, Dict, Any
from pypushdeer import PushDeer
from logging_config import init_logger

logger = init_logger()


class LogEmoji:
    """日志 Emoji 常量"""
    SUCCESS = "✅"
    FAIL = "❌"
    WARNING = "⚠️ "
    ERROR = "🔴"
    INFO = "ℹ️ "
    START = "🚀"
    END = "🏁"
    BUY = "💰"
    ALERT = "🔔"
    DATA = "📊"
    STRATEGY = "📈"
    PRICE = "💵"


class PushService:
    """推送服务 - 支持多渠道"""

    def __init__(self, push_channels: Dict[str, str] = None):
        self.channels = push_channels or {}

    def send(self, title: str, content: str) -> bool:
        """发送推送 - 向所有配置的渠道发送"""
        if not self.channels:
            logger.info(f"{LogEmoji.WARNING} 未配置推送渠道，跳过推送通知。")
            return False

        any_success = False
        for channel, key in self.channels.items():
            try:
                if channel == "pushdeer":
                    success = self._send_pushdeer(key, title, content)
                elif channel == "bark":
                    success = self._send_bark(key, title, content)
                elif channel == "serverchan":
                    success = self._send_serverchan(key, title, content)
                else:
                    logger.warning(f"{LogEmoji.WARNING} 未知的推送渠道: {channel}")
                    continue
                if success:
                    any_success = True
            except Exception as e:
                logger.error(f"{LogEmoji.ERROR} 推送渠道 {channel} 发送失败: {e}")

        if any_success:
            logger.info(f"{LogEmoji.SUCCESS} 推送通知发送成功。")
        return any_success

    def _send_pushdeer(self, push_key: str, title: str, content: str) -> bool:
        """PushDeer 推送"""
        pushdeer = PushDeer(pushkey=push_key)
        pushdeer.send_text(title, desp=content)
        logger.info(f"{LogEmoji.SUCCESS} PushDeer 推送发送成功。")
        return True

    def _send_bark(self, bark_url: str, title: str, content: str) -> bool:
        """Bark 推送（iOS）"""
        import requests
        url = f"{bark_url.rstrip('/')}/{title}/{content}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            logger.info(f"{LogEmoji.SUCCESS} Bark 推送发送成功。")
            return True
        else:
            logger.warning(f"{LogEmoji.WARNING} Bark 推送失败，状态码: {response.status_code}")
            return False

    def _send_serverchan(self, sendkey: str, title: str, content: str) -> bool:
        """Server酱推送"""
        import requests
        url = f"https://sctapi.ftqq.com/{sendkey}.send"
        response = requests.post(url, data={"title": title, "desp": content}, timeout=10)
        if response.status_code == 200 and response.json().get("code") == 0:
            logger.info(f"{LogEmoji.SUCCESS} Server酱推送发送成功。")
            return True
        else:
            logger.warning(f"{LogEmoji.WARNING} Server酱推送失败")
            return False


def retry_request(func, *args, retries: int = 3, delays: tuple = (1, 3, 5), **kwargs) -> Optional[Any]:
    """带重试的请求函数"""
    for i, delay in enumerate(delays[:retries]):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.warning(f"{LogEmoji.WARNING} 第 {i + 1} 次尝试失败: {e}")
            if i < retries - 1:
                time.sleep(delay)
            else:
                logger.error(f"{LogEmoji.ERROR} 重试 {retries} 次后仍失败: {e}")
                return None
    return None
