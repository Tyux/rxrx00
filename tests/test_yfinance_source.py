## tests/test_yfinance_source.py
import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
import numpy as np
from data.yfinance_source import YFinanceSource


class TestYFinanceSource(unittest.TestCase):
    def _make_mock_kline(self, prices):
        """创建模拟K线数据（Ticker.history 格式，无 MultiIndex）"""
        dates = pd.date_range(start="2020-01-01", periods=len(prices), freq="YE")
        data = pd.DataFrame({
            "Open": prices,
            "High": [p * 1.02 for p in prices],
            "Low": [p * 0.98 for p in prices],
            "Close": prices,
            "Volume": [1000000] * len(prices)
        }, index=dates)
        return data

    def _mock_ticker(self, mock_yf, return_value):
        """配置 mock yf.Ticker 返回指定数据"""
        mock_ticker = MagicMock()
        mock_ticker.history.return_value = return_value
        mock_yf.Ticker.return_value = mock_ticker

    @patch("data.yfinance_source.yf")
    def test_get_kline(self, mock_yf):
        """获取K线数据"""
        prices = [100, 110, 120, 130, 140, 150]
        self._mock_ticker(mock_yf, self._make_mock_kline(prices))
        source = YFinanceSource()
        df = source.get_kline("SPY", period="max", interval="1mo")
        self.assertIsInstance(df, pd.DataFrame)
        self.assertIn("Close", df.columns)

    @patch("data.yfinance_source.yf")
    def test_get_ma(self, mock_yf):
        """计算MA5"""
        prices = [100, 110, 120, 130, 140, 150]
        self._mock_ticker(mock_yf, self._make_mock_kline(prices))
        source = YFinanceSource()
        ma5 = source.get_ma("SPY", period="max", interval="1mo", window=5)
        # 最近5个收盘价均值: (110+120+130+140+150)/5 = 130
        self.assertAlmostEqual(ma5, 130.0)

    @patch("data.yfinance_source.yf")
    def test_get_current_price(self, mock_yf):
        """获取当前价格"""
        prices = [100, 110, 120, 130, 140, 150]
        self._mock_ticker(mock_yf, self._make_mock_kline(prices))
        source = YFinanceSource()
        price = source.get_current_price("SPY")
        self.assertEqual(price, 150)

    @patch("data.yfinance_source.yf")
    def test_get_ma_daily(self, mock_yf):
        """日K线MA120"""
        prices = list(range(100, 221))  # 121个数据点
        dates = pd.date_range(start="2025-01-01", periods=len(prices), freq="B")
        data = pd.DataFrame({
            "Open": prices,
            "High": [p * 1.02 for p in prices],
            "Low": [p * 0.98 for p in prices],
            "Close": prices,
            "Volume": [1000000] * len(prices)
        }, index=dates)
        self._mock_ticker(mock_yf, data)

        source = YFinanceSource()
        ma120 = source.get_ma("AAPL", period="1y", interval="1d", window=120)
        # 最近120个收盘价均值
        expected = np.mean(prices[-120:])
        self.assertAlmostEqual(ma120, expected, places=1)

    @patch("data.yfinance_source.yf")
    def test_get_kline_empty(self, mock_yf):
        """空数据返回"""
        self._mock_ticker(mock_yf, pd.DataFrame())
        source = YFinanceSource()
        df = source.get_kline("INVALID", period="1y", interval="1d")
        self.assertTrue(df.empty)


if __name__ == "__main__":
    unittest.main()
