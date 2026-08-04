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

        ticker = yf.Ticker(symbol)
        result = retry_request(
            ticker.history,
            period=period,
            interval=interval,
            auto_adjust=True,
        )

        if result is None or result.empty:
            logger.warning(f"{LogEmoji.WARNING} {symbol} K线数据为空")
            return pd.DataFrame()

        # Ticker.history() 不会返回 MultiIndex，但保险起见
        if isinstance(result.columns, pd.MultiIndex):
            result.columns = result.columns.get_level_values(-1)

        logger.info(f"{LogEmoji.SUCCESS} 获取 {symbol} K线数据成功，共 {len(result)} 条")
        return result

    def get_ma(self, symbol: str, period: str, interval: str, window: int) -> float:
        """获取均线值"""
        df = self.get_kline(symbol, period, interval)
        if df.empty or len(df) < window:
            logger.warning(f"{LogEmoji.WARNING} {symbol} 数据不足 {window} 条，无法计算 MA{window}")
            return 0.0

        ma_value = df["Close"].dropna().iloc[-window:].mean()
        if pd.isna(ma_value):
            logger.warning(f"{LogEmoji.WARNING} {symbol} MA{window} 计算结果为 NaN")
            return 0.0
        logger.info(f"{LogEmoji.DATA} {symbol} MA{window} = {ma_value:.2f}")
        return round(float(ma_value), 2)

    def get_current_price(self, symbol: str) -> float:
        """获取当前价格（最新有效收盘价）"""
        df = self.get_kline(symbol, period="5d", interval="1d")
        if df.empty:
            logger.warning(f"{LogEmoji.WARNING} {symbol} 无法获取当前价格")
            return 0.0

        # 跳过 NaN（周末/盘中未收盘等）
        close = df["Close"].dropna()
        if close.empty:
            logger.warning(f"{LogEmoji.WARNING} {symbol} 当前价格数据为空")
            return 0.0

        price = float(close.iloc[-1])
        logger.info(f"{LogEmoji.PRICE} {symbol} 当前价格 = {price:.2f}")
        return round(price, 2)
