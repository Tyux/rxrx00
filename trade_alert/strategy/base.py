# strategy/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class SignalResult:
    """策略信号结果"""
    strategy_name: str
    symbol: str
    signal_type: str  # buy / add_position / none
    message: str
    details: Dict[str, Any] = field(default_factory=dict)


class BaseStrategy(ABC):
    """策略抽象基类"""

    @abstractmethod
    def check(self) -> List[SignalResult]:
        """执行策略检查，返回信号列表"""
        pass
