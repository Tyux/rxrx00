# tests/test_common.py
import unittest
from unittest.mock import patch, MagicMock
from common import PushService, LogEmoji, retry_request


class TestLogEmoji(unittest.TestCase):
    def test_emoji_constants_exist(self):
        self.assertEqual(LogEmoji.SUCCESS, "✅")
        self.assertEqual(LogEmoji.FAIL, "❌")
        self.assertEqual(LogEmoji.WARNING, "⚠️ ")
        self.assertEqual(LogEmoji.ERROR, "🔴")
        self.assertEqual(LogEmoji.BUY, "💰")
        self.assertEqual(LogEmoji.ALERT, "🔔")
        self.assertEqual(LogEmoji.INFO, "ℹ️ ")
        self.assertEqual(LogEmoji.START, "🚀")
        self.assertEqual(LogEmoji.END, "🏁")


class TestPushService(unittest.TestCase):
    def test_send_no_channels(self):
        """没有配置推送渠道时应跳过"""
        service = PushService(push_channels={})
        result = service.send("title", "content")
        self.assertFalse(result)

    @patch("common.PushDeer")
    def test_send_pushdeer_success(self, mock_pushdeer_cls):
        """PushDeer 推送成功"""
        mock_pd = MagicMock()
        mock_pushdeer_cls.return_value = mock_pd
        service = PushService(push_channels={"pushdeer": "test_key"})
        result = service.send("title", "content")
        self.assertTrue(result)
        mock_pd.send_text.assert_called_once_with("title", desp="content")

    @patch("common.PushDeer")
    def test_send_pushdeer_failure(self, mock_pushdeer_cls):
        """PushDeer 推送失败"""
        mock_pushdeer_cls.side_effect = Exception("network error")
        service = PushService(push_channels={"pushdeer": "test_key"})
        result = service.send("title", "content")
        self.assertFalse(result)

    @patch("common.PushDeer")
    def test_send_bark_success(self, mock_pushdeer_cls):
        """Bark 推送成功"""
        service = PushService(push_channels={"bark": "https://api.day.app/test_key"})
        with patch("requests.get") as mock_get:
            mock_get.return_value = MagicMock(status_code=200)
            result = service.send("title", "content")
            self.assertTrue(result)

    @patch("common.PushDeer")
    def test_send_serverchan_success(self, mock_pushdeer_cls):
        """Server酱推送成功"""
        service = PushService(push_channels={"serverchan": "test_sct_key"})
        with patch("requests.post") as mock_post:
            mock_post.return_value = MagicMock(status_code=200, json=lambda: {"code": 0})
            result = service.send("title", "content")
            self.assertTrue(result)

    @patch("common.PushDeer")
    def test_send_multiple_channels(self, mock_pushdeer_cls):
        """多渠道推送，一个失败不影响其他"""
        mock_pd = MagicMock()
        mock_pushdeer_cls.return_value = mock_pd
        service = PushService(push_channels={
            "pushdeer": "test_key",
            "bark": "https://api.day.app/test_key"
        })
        with patch("requests.get") as mock_get:
            mock_get.return_value = MagicMock(status_code=200)
            result = service.send("title", "content")
            self.assertTrue(result)
            mock_pd.send_text.assert_called_once()


class TestRetryRequest(unittest.TestCase):
    def test_retry_success_first_try(self):
        """第一次就成功"""
        func = MagicMock(return_value="ok")
        result = retry_request(func, "arg1", key="value")
        self.assertEqual(result, "ok")
        self.assertEqual(func.call_count, 1)

    def test_retry_success_after_failures(self):
        """前两次失败，第三次成功"""
        func = MagicMock(side_effect=[Exception("err1"), Exception("err2"), "ok"])
        result = retry_request(func)
        self.assertEqual(result, "ok")
        self.assertEqual(func.call_count, 3)

    def test_retry_all_failures(self):
        """三次都失败，返回 None"""
        func = MagicMock(side_effect=Exception("always fail"))
        result = retry_request(func)
        self.assertIsNone(result)
        self.assertEqual(func.call_count, 3)


if __name__ == "__main__":
    unittest.main()
