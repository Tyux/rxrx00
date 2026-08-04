#!/bin/bash
# 交易提醒本地运行脚本

# 设置推送密钥（按需取消注释）
# export PUSHDEER_SENDKEY="your_pushdeer_key"
# export BARK_KEY="https://api.day.app/your_bark_key"
# export SERVERCHAN_KEY="your_serverchan_key"

# 配置文件路径（可选）
# export TRADE_ALERT_CONFIG="/path/to/config.yaml"

# 运行
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"
python main.py
