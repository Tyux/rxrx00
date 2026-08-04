# data/base.py
from abc import ABC, abstractmethod
import pandas as pd


class BaseDataSource(ABC):
    """数据源抽象基类"""

    @abstractmethod
    def get_kline(self, symbol: str, period: str, interval: str) -> pd.DataFrame:
        """获取K线数据，返回 DataFrame（列：Open, High, Low, Close, Volume）"""
        pass

    @abstractmethod
    def get_ma(self, symbol: str, period: str, interval: str, window: int) -> float:
        """获取均线值"""
        pass

    @abstractmethod
    def get_current_price(self, symbol: str) -> float:
        """获取当前价格"""
        pass
