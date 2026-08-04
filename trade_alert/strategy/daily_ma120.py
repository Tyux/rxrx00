# strategy/daily_ma120.py
import os
import json
import logging
from datetime import datetime, timezone
from typing import List, Optional
from data.base import BaseDataSource
from strategy.base import BaseStrategy, SignalResult
from common import LogEmoji, logger


class StateManager:
    """状态管理器"""

    def __init__(self, state_path: str):
        self.state_path = state_path
        self.state = {"daily_ma120": {}, "last_run": ""}

    def load(self) -> dict:
        """加载状态"""
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    self.state = json.load(f)
                logger.info(f"{LogEmoji.SUCCESS} 状态文件加载成功")
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"{LogEmoji.WARNING} 状态文件损坏，重置为初始状态: {e}")
                self.state = {"daily_ma120": {}, "last_run": ""}
        else:
            self.state = {"daily_ma120": {}, "last_run": ""}
        return self.state

    def save(self) -> None:
        """保存状态"""
        self.state["last_run"] = datetime.now(timezone.utc).isoformat()
        os.makedirs(os.path.dirname(self.state_path) or ".", exist_ok=True)
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)
        logger.info(f"{LogEmoji.SUCCESS} 状态文件保存成功")

    def get_symbol_level(self, symbol: str) -> int:
        """获取标的触发级别"""
        return self.state.get("daily_ma120", {}).get(symbol, {}).get("level", 0)

    def get_first_trigger_price(self, symbol: str) -> Optional[float]:
        """获取第一级触发价格"""
        return self.state.get("daily_ma120", {}).get(symbol, {}).get("first_trigger_price")

    def set_symbol_level(self, symbol: str, level: int, first_trigger_price: float = None) -> None:
        """设置标的触发级别"""
        if "daily_ma120" not in self.state:
            self.state["daily_ma120"] = {}
        if symbol not in self.state["daily_ma120"]:
            self.state["daily_ma120"][symbol] = {"level": 0, "first_trigger_price": None, "last_check_date": ""}
        self.state["daily_ma120"][symbol]["level"] = level
        if first_trigger_price is not None:
            self.state["daily_ma120"][symbol]["first_trigger_price"] = first_trigger_price
        self.state["daily_ma120"][symbol]["last_check_date"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")


class DailyMA120Strategy(BaseStrategy):
    """日K线MA120策略"""

    def __init__(self, data_source: BaseDataSource, symbols: list,
                 first_buy_threshold: float, second_buy_drop: float,
                 state_path: str = "state.json"):
        self.data_source = data_source
        self.symbols = symbols
        self.first_buy_threshold = first_buy_threshold
        self.second_buy_drop = second_buy_drop
        self.state_manager = StateManager(state_path)
        self.state_manager.load()

    def check(self) -> List[SignalResult]:
        """检查日K线MA120策略"""
        results = []
        symbol_count = len(self.symbols)
        invest_ratio_per_symbol = round(20 / symbol_count, 1)
        invest_ratio_str = f"{invest_ratio_per_symbol:g}%"

        for symbol_info in self.symbols:
            symbol = symbol_info["symbol"] if isinstance(symbol_info, dict) else symbol_info
            industry = symbol_info.get("industry", "") if isinstance(symbol_info, dict) else ""

            try:
                ma120 = self.data_source.get_ma(symbol, period="1y", interval="1d", window=120)
                current_price = self.data_source.get_current_price(symbol)

                if ma120 == 0.0 or current_price == 0.0:
                    results.append(SignalResult(
                        strategy_name="daily_ma120",
                        symbol=symbol,
                        signal_type="none",
                        message=f"{symbol} 数据获取失败",
                        details={"ma120": ma120, "current_price": current_price}
                    ))
                    continue

                deviation = round((current_price - ma120) / ma120 * 100, 2)
                current_level = self.state_manager.get_symbol_level(symbol)
                first_trigger_price = self.state_manager.get_first_trigger_price(symbol)

                # 第一级判断：价格 <= MA120 × first_buy_threshold
                if current_price <= ma120 * self.first_buy_threshold and current_level < 1:
                    logger.info(f"{LogEmoji.BUY} {symbol} 价格低于MA120的{(1 - self.first_buy_threshold) * 100:.0f}%！"
                                f"当前 {current_price}，MA120 {ma120}（偏离 {deviation}%）")
                    self.state_manager.set_symbol_level(symbol, 1, first_trigger_price=current_price)
                    self.state_manager.save()
                    results.append(SignalResult(
                        strategy_name="daily_ma120",
                        symbol=symbol,
                        signal_type="buy",
                        message=f"🔔 {symbol} 价格低于MA120的{(1 - self.first_buy_threshold) * 100:.0f}%！\n"
                                f"当前 {current_price}，MA120 {ma120}，偏离 {deviation}%\n"
                                f"行业：{industry}\n"
                                f"建议买入：投入总资金的 {invest_ratio_str}\n"
                                f"（{symbol_count} 家公司，每家 {invest_ratio_str}）",
                        details={
                            "ma120": ma120,
                            "current_price": current_price,
                            "deviation": f"{deviation}%",
                            "industry": industry,
                            "invest_ratio": invest_ratio_str,
                            "level": 1
                        }
                    ))

                # 第二级判断：从第一级触发价再跌 second_buy_drop
                elif current_level == 1 and first_trigger_price is not None:
                    second_trigger_price = first_trigger_price * (1 - self.second_buy_drop)
                    if current_price <= second_trigger_price:
                        logger.info(f"{LogEmoji.BUY} {symbol} 从第一级买入价再跌{self.second_buy_drop * 100:.0f}%！"
                                    f"当前 {current_price}，第一级买入价 {first_trigger_price}")
                        self.state_manager.set_symbol_level(symbol, 2)
                        self.state_manager.save()
                        results.append(SignalResult(
                            strategy_name="daily_ma120",
                            symbol=symbol,
                            signal_type="add_position",
                            message=f"🔔 {symbol} 从第一级买入价再跌{self.second_buy_drop * 100:.0f}%！\n"
                                    f"当前 {current_price}，第一级买入价 {first_trigger_price}\n"
                                    f"建议加仓：再投入总资金的 {invest_ratio_str}",
                            details={
                                "ma120": ma120,
                                "current_price": current_price,
                                "deviation": f"{deviation}%",
                                "first_trigger_price": first_trigger_price,
                                "second_trigger_price": second_trigger_price,
                                "invest_ratio": invest_ratio_str,
                                "level": 2
                            }
                        ))
                    else:
                        results.append(SignalResult(
                            strategy_name="daily_ma120",
                            symbol=symbol,
                            signal_type="none",
                            message=f"{symbol} 已触发第一级，等待第二级。当前 {current_price}，"
                                    f"第二级触发价 {second_trigger_price:.2f}",
                            details={
                                "ma120": ma120,
                                "current_price": current_price,
                                "deviation": f"{deviation}%",
                                "level": 1
                            }
                        ))
                else:
                    logger.info(f"{LogEmoji.DATA} {symbol} 价格正常。当前 {current_price}，MA120 {ma120}（偏离 {deviation}%）")
                    results.append(SignalResult(
                        strategy_name="daily_ma120",
                        symbol=symbol,
                        signal_type="none",
                        message=f"{symbol} 价格正常。当前 {current_price}，MA120 {ma120}，偏离 {deviation}%",
                        details={
                            "ma120": ma120,
                            "current_price": current_price,
                            "deviation": f"{deviation}%"
                        }
                    ))
            except Exception as e:
                logger.error(f"{LogEmoji.ERROR} {symbol} 日K线MA120策略检查失败: {e}")
                results.append(SignalResult(
                    strategy_name="daily_ma120",
                    symbol=symbol,
                    signal_type="none",
                    message=f"{symbol} 策略检查失败: {e}",
                    details={}
                ))

        return results
