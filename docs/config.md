# 配置说明

## 配置优先级

**环境变量 > YAML 配置文件 > 代码默认值**

加载流程：
1. `AppConfig.__init__()` 先用代码默认值初始化
2. 读取 YAML 文件覆盖默认值
3. 读取环境变量覆盖推送密钥

## config.yaml 完整配置

```yaml
# 年龄，用于年K线MA5策略的SPY/QQQ比例
age: 30

# 检查模式：close（收盘后检查）或 intraday（盘中检查）
check_mode: close

# 盘中检查频率（分钟），仅 intraday 模式生效
intraday_interval: 60

# 策略1：年K线MA5
yearly_ma5:
  symbols:
    - SPY
    - QQQ

# 策略2：日K线MA120
daily_ma120:
  symbols:
    - symbol: AAPL
      industry: 科技
    - symbol: JPM
      industry: 金融
    - symbol: KO
      industry: 食品
    - symbol: XOM
      industry: 能源
    - symbol: JNJ
      industry: 医疗
  first_buy_threshold: 0.85    # 第一级触发阈值（MA120 × 此值）
  second_buy_drop: 0.20        # 第二级加仓跌幅（从第一级买入价再跌此比例）

# 推送渠道（需配合环境变量设置密钥）
push_channels:
  - pushdeer
```

## 配置项说明

### age

- 类型：int
- 默认：30
- 用途：年K线MA5策略中 SPY 的占比 = `age / 100`，QQQ 占剩余

### check_mode

- 类型：`close` | `intraday`
- 默认：`close`
- close：每天收盘后检查一次
- intraday：盘中每小时检查一次

### yearly_ma5.symbols

- 类型：list[str]
- 默认：`[SPY, QQQ]`
- 年K线MA5策略的监控标的，yfinance ticker 格式

### daily_ma120.symbols

- 类型：list[str | dict]
- 默认：5 家大盘股
- 支持 `str`（如 `"AAPL"`）或 `dict`（如 `{"symbol": "AAPL", "industry": "科技"}`）
- industry 字段仅用于推送消息展示，不影响策略逻辑

### daily_ma120.first_buy_threshold

- 类型：float
- 默认：0.85
- 第一级触发：当前价格 ≤ MA120 × first_buy_threshold

### daily_ma120.second_buy_drop

- 类型：float
- 默认：0.20
- 第二级加仓：当前价格 ≤ 第一级触发价 × (1 - second_buy_drop)

### push_channels

- 类型：list[str]
- 默认：`[pushdeer]`
- 可选值：`pushdeer`、`bark`、`serverchan`

## 环境变量

| 变量 | 必需 | 说明 |
|------|------|------|
| `PUSHDEER_SENDKEY` | 启用 pushdeer 时 | PushDeer 推送密钥 |
| `BARK_KEY` | 启用 bark 时 | Bark 推送 URL（含域名） |
| `SERVERCHAN_KEY` | 启用 serverchan 时 | Server酱 SendKey |
| `TRADE_ALERT_CONFIG` | 可选 | 自定义配置文件路径，为空则使用默认 config.yaml |

## 自定义配置文件

通过环境变量 `TRADE_ALERT_CONFIG` 指定配置文件路径：

```bash
export TRADE_ALERT_CONFIG="/path/to/your/config.yaml"
python main.py
```

不设置时，默认读取项目根目录下的 `config.yaml`。
