# strategy/yearly_ma5.py
import logging
from typing import List
from data.base import BaseDataSource
from strategy.base import BaseStrategy, SignalResult
from common import LogEmoji, logger


class YearlyMA5Strategy(BaseStrategy):
    """年K线MA5策略"""

    def __init__(self, data_source: BaseDataSource, age: int, symbols: List[str]):
        self.data_source = data_source
        self.age = age
        self.symbols = symbols

    def check(self) -> List[SignalResult]:
        """检查年K线是否碰到MA5"""
        results = []
        spy_ratio = self.age / 100
        qqq_ratio = 1 - spy_ratio

        for symbol in self.symbols:
            try:
                ma5 = self.data_source.get_ma(symbol, period="max", interval="1mo", window=60)
                current_price = self.data_source.get_current_price(symbol)

                if ma5 == 0.0 or current_price == 0.0:
                    results.append(SignalResult(
                        strategy_name="yearly_ma5",
                        symbol=symbol,
                        signal_type="none",
                        message=f"{symbol} 数据获取失败，无法判断",
                        details={"ma5": ma5, "current_price": current_price}
                    ))
                    continue

                deviation = round((current_price - ma5) / ma5 * 100, 2)

                if current_price <= ma5:
                    logger.info(f"{LogEmoji.BUY} {symbol} 年K碰到MA5！当前价格 {current_price} <= MA5 {ma5}（偏离 {deviation}%）")
                    results.append(SignalResult(
                        strategy_name="yearly_ma5",
                        symbol=symbol,
                        signal_type="buy",
                        message=f"🔔 {symbol} 年K碰到MA5！当前 {current_price}，MA5 {ma5}，偏离 {deviation}%\n"
                                f"建议买入：标普500（SPY）{spy_ratio:.0%}，纳指（QQQ）{qqq_ratio:.0%}\n"
                                f"投入金额 = 可随意支配投资资金 × 50%",
                        details={
                            "ma5": ma5,
                            "current_price": current_price,
                            "deviation": f"{deviation}%",
                            "spy_ratio": f"{int(spy_ratio * 100)}%",
                            "qqq_ratio": f"{int(qqq_ratio * 100)}%",
                            "invest_ratio": "50%"
                        }
                    ))
                else:
                    logger.info(f"{LogEmoji.DATA} {symbol} 年K未碰到MA5。当前 {current_price}，MA5 {ma5}（偏离 +{deviation}%）")
                    results.append(SignalResult(
                        strategy_name="yearly_ma5",
                        symbol=symbol,
                        signal_type="none",
                        message=f"{symbol} 年K未碰到MA5。当前 {current_price}，MA5 {ma5}，偏离 +{deviation}%",
                        details={
                            "ma5": ma5,
                            "current_price": current_price,
                            "deviation": f"+{deviation}%"
                        }
                    ))
            except Exception as e:
                logger.error(f"{LogEmoji.ERROR} {symbol} 年K线MA5策略检查失败: {e}")
                results.append(SignalResult(
                    strategy_name="yearly_ma5",
                    symbol=symbol,
                    signal_type="none",
                    message=f"{symbol} 策略检查失败: {e}",
                    details={}
                ))

        return results
