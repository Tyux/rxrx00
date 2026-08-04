# main.py
import os
import sys
from logging_config import init_logger
from common import LogEmoji, PushService
from config import AppConfig
from data.yfinance_source import YFinanceSource
from strategy.yearly_ma5 import YearlyMA5Strategy
from strategy.daily_ma120 import DailyMA120Strategy

logger = init_logger()


def format_results(all_results, config: AppConfig) -> tuple:
    """格式化所有策略结果"""
    title_parts = []
    content_lines = []
    has_signal = False

    for result in all_results:
        if result.signal_type in ("buy", "add_position"):
            has_signal = True
            title_parts.append(f"{result.symbol} {result.signal_type}")
            content_lines.append(result.message)
            content_lines.append("")
        elif result.signal_type == "none":
            content_lines.append(f"  {result.message}")
            content_lines.append("")

    if has_signal:
        title = f"🔔 交易提醒: {', '.join(title_parts)}"
    else:
        title = "📊 交易监控: 暂无信号"

    # 添加策略3信息
    content_lines.append("─" * 30)
    content_lines.append(f"💡 自由资金: 剩余 10% 可随意支配")

    content = "\n".join(content_lines)
    return title, content


def main():
    """主函数"""
    try:
        # 1. 加载配置
        logger.info(f"{LogEmoji.START} 步骤 1: 加载配置")
        config_path = os.environ.get("TRADE_ALERT_CONFIG", None)
        config = AppConfig(config_path=config_path)

        logger.info(f"{LogEmoji.INFO} 年龄: {config.age}, 检查模式: {config.check_mode}")
        logger.info(f"{LogEmoji.INFO} 年K线MA5标的: {config.yearly_ma5_symbols}")
        logger.info(f"{LogEmoji.INFO} 日K线MA120标的: {[s['symbol'] if isinstance(s, dict) else s for s in config.daily_ma120_symbols]}")

        # 2. 初始化数据源
        logger.info(f"{LogEmoji.START} 步骤 2: 初始化数据源")
        data_source = YFinanceSource()

        # 3. 执行策略
        logger.info(f"{LogEmoji.START} 步骤 3: 执行策略检查")
        all_results = []

        # 策略1：年K线MA5
        logger.info(f"{LogEmoji.STRATEGY} 执行策略1: 年K线MA5")
        yearly_strategy = YearlyMA5Strategy(
            data_source=data_source,
            age=config.age,
            symbols=config.yearly_ma5_symbols
        )
        yearly_results = yearly_strategy.check()
        all_results.extend(yearly_results)

        # 策略2：日K线MA120
        logger.info(f"{LogEmoji.STRATEGY} 执行策略2: 日K线MA120")
        state_path = os.path.join(os.path.dirname(__file__), "state.json")
        daily_strategy = DailyMA120Strategy(
            data_source=data_source,
            symbols=config.daily_ma120_symbols,
            first_buy_threshold=config.daily_ma120_first_buy_threshold,
            second_buy_drop=config.daily_ma120_second_buy_drop,
            state_path=state_path
        )
        daily_results = daily_strategy.check()
        all_results.extend(daily_results)

        # 4. 格式化结果
        logger.info(f"{LogEmoji.START} 步骤 4: 格式化结果")
        title, content = format_results(all_results, config)
        logger.info(f"\n{LogEmoji.END}========== 监控总结 ==========\n{title}\n{content}")

    except Exception as e:
        logger.error(f"{LogEmoji.ERROR} 主程序执行过程中发生未预期的错误: {e}")
        title, content = "# 脚本执行出错", str(e)

    # 5. 发送推送
    logger.info(f"{LogEmoji.START} 步骤 5: 发送推送")
    push_channels = config.push_channels if "config" in locals() else {}
    push_service = PushService(push_channels=push_channels)
    push_service.send(title, content)
    logger.info(f"{LogEmoji.END} 监控完成")


if __name__ == "__main__":
    main()
