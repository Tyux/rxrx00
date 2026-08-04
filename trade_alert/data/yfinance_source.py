# data/yfinance_source.py
import logging
import pandas as pd
import yfinance as yf
from data.base import BaseDataSource
from common import LogEmoji, retry_request, logger


class YFinanceSource(BaseDataSource):
    """yfinance 数据源实现"""

    def get_kline(self, symbol: str, period: str, interval: str) -> pd.DataFrame:
        """获取K线数据"""
        logger.info(f"{LogEmoji.DATA} 获取 {symbol} K线数据 (period={period}, interval={interval})")

        result = retry_request(
            yf.download,
            tickers=symbol,
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False,
        )

        if result is None or result.empty:
            logger.warning(f"{LogEmoji.WARNING} {symbol} K线数据为空")
            return pd.DataFrame()

        # 处理 MultiIndex 列（yfinance 返回格式）
        if isinstance(result.columns, pd.MultiIndex):
            result = result.xs(symbol, axis=1, level=0)

        logger.info(f"{LogEmoji.SUCCESS} 获取 {symbol} K线数据成功，共 {len(result)} 条")
        return result

    def get_ma(self, symbol: str, period: str, interval: str, window: int) -> float:
        """获取均线值"""
        df = self.get_kline(symbol, period, interval)
        if df.empty or len(df) < window:
            logger.warning(f"{LogEmoji.WARNING} {symbol} 数据不足 {window} 条，无法计算 MA{window}")
            return 0.0

        ma_value = df["Close"].iloc[-window:].mean()
        logger.info(f"{LogEmoji.DATA} {symbol} MA{window} = {ma_value:.2f}")
        return round(float(ma_value), 2)

    def get_current_price(self, symbol: str) -> float:
        """获取当前价格（最新收盘价）"""
        df = self.get_kline(symbol, period="5d", interval="1d")
        if df.empty:
            logger.warning(f"{LogEmoji.WARNING} {symbol} 无法获取当前价格")
            return 0.0

        price = float(df["Close"].iloc[-1])
        logger.info(f"{LogEmoji.PRICE} {symbol} 当前价格 = {price:.2f}")
        return round(price, 2)
