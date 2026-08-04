# 运行指南

## 环境准备

```bash
# Python 3.9+
pip install -r requirements.txt
```

依赖列表：

| 包 | 版本 | 用途 |
|---|------|------|
| yfinance | ≥0.2.0 | 美股行情数据 |
| pypushdeer | ≥0.0.1 | PushDeer 推送 |
| requests | ≥2.28.0 | Bark/Server酱 HTTP 请求 |
| pyyaml | ≥6.0 | 配置文件解析 |
| pandas | ≥1.5.0 | 数据处理 |

## 本地运行

### 快速开始

```bash
# 1. 设置推送密钥（至少配置一个）
export PUSHDEER_SENDKEY="your_key"

# 2. 运行
python main.py
```

### 使用脚本

编辑 `run_local.sh`，取消注释并填入密钥：

```bash
export PUSHDEER_SENDKEY="your_pushdeer_key"
# export BARK_KEY="https://api.day.app/your_bark_key"
# export SERVERCHAN_KEY="your_serverchan_key"
```

然后执行：

```bash
chmod +x run_local.sh
./run_local.sh
```

### 自定义配置

```bash
export TRADE_ALERT_CONFIG="/path/to/your/config.yaml"
python main.py
```

## GitHub Actions 运行

### 配置步骤

1. Fork 本仓库
2. 进入仓库 **Settings → Secrets and variables → Actions**
3. 添加所需密钥：

| Secret 名称 | 说明 |
|-------------|------|
| `PUSHDEER_SENDKEY` | PushDeer 推送密钥 |
| `BARK_KEY` | Bark 推送 URL |
| `SERVERCHAN_KEY` | Server酱 SendKey |

4. 推送代码到 `main` 分支，或在 Actions 页面手动触发

### 定时任务

`.github/workflows/alert.yml` 已配置以下定时任务：

| 时间（UTC） | 北京时间 | 说明 |
|-------------|---------|------|
| 21:00 周一至周五 | 05:00 | 收盘模式：美股收盘后检查 |
| 14:30 周一至周五 | 22:30 | 盘中模式：开盘前 |
| 15:00-20:00 每小时 | 23:00-04:00 | 盘中模式：交易时段 |

### 其他配置

- **keepalive**：使用 `liskin/gh-workflow-keepalive` 防止仓库被 GitHub 判定为不活跃
- **清理历史**：使用 `Mattraks/delete-workflow-runs` 自动清理 7 天前的成功运行记录

## 运行测试

```bash
python -m pytest tests/ -v
```

测试覆盖：

| 文件 | 覆盖模块 |
|------|---------|
| test_common.py | PushService、retry_request |
| test_config.py | AppConfig 加载 |
| test_yearly_ma5.py | 年K线MA5策略 |
| test_daily_ma120.py | 日K线MA120策略、StateManager |
| test_yfinance_source.py | YFinanceSource |
| test_integration.py | 端到端集成 |

## 注意事项

- yfinance 依赖网络访问，在国内可能需要代理（`HTTPS_PROXY`）
- GitHub Actions 运行在海外服务器，无需代理
- `state.json` 记录日K线MA120策略的触发状态，删除后所有标的从第一级重新开始
- 年K线MA5策略使用 `interval="1y"` 获取年K数据，yfinance 年K数据长度有限
