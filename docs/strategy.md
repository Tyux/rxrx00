# 策略实现

## 信号结构

所有策略的 `check()` 方法返回 `List[SignalResult]`：

```python
@dataclass
class SignalResult:
    strategy_name: str    # "yearly_ma5" / "daily_ma120"
    symbol: str           # "SPY" / "AAPL"
    signal_type: str      # "buy" / "add_position" / "none"
    message: str          # 推送消息文本
    details: dict         # 详细数据
```

## 策略一：年K线 MA5

**文件**：`strategy/yearly_ma5.py`

### 逻辑

```
对每个标的（SPY, QQQ）:
  获取 MA5（年K线，window=5）
  获取当前价格
  if 当前价格 ≤ MA5:
    → 买入信号
  else:
    → 无信号
```

### 买入建议

- 投入可投资资金的 50%
- SPY 占 `年龄/100`，QQQ 占剩余比例
- 例：30 岁 → SPY 30% + QQQ 20%

### 关键参数

| 参数 | 来源 | 说明 |
|------|------|------|
| `age` | config.yaml | 用于计算 SPY/QQQ 比例 |
| `symbols` | config.yaml | 默认 `[SPY, QQQ]` |
| `ma_window` | 硬编码 5 | MA5 均线窗口 |

## 策略二：日K线 MA120

**文件**：`strategy/daily_ma120.py`

### 逻辑

```
对每个标的:
  获取 MA120（日K线，window=120）
  获取当前价格
  计算偏离度 = (当前价格 - MA120) / MA120

  if 未触发且 当前价格 ≤ MA120 × 0.85:
    → 第一级买入信号，记录 level=1 和触发价格

  elif level=1 且 当前价格 ≤ 第一级触发价 × 0.80:
    → 第二级加仓信号，记录 level=2

  elif 当前价格 > MA120:
    → (卖出信号，仅在回测中实现，提醒中不主动推送)

  else:
    → 无信号
```

### 买入建议

- 第一级：投入总资金的 20%，多家公司平分
- 第二级：再投入总资金的 20%，多家公司平分
- 例：5 家公司 → 每家第一级 4%，第二级再 4%

### 关键参数

| 参数 | config.yaml 键 | 默认值 | 说明 |
|------|---------------|--------|------|
| `first_buy_threshold` | `daily_ma120.first_buy_threshold` | 0.85 | 第一级触发阈值 |
| `second_buy_drop` | `daily_ma120.second_buy_drop` | 0.20 | 第二级加仓跌幅 |
| `symbols` | `daily_ma120.symbols` | 5 家大盘股 | 可含 industry 字段 |

### 状态管理

`StateManager` 通过 JSON 文件（`state.json`）持久化触发状态：

```json
{
  "daily_ma120": {
    "AAPL": {
      "level": 1,
      "first_trigger_price": 150.0,
      "last_check_date": "2026-08-04"
    }
  },
  "last_run": "2026-08-04T21:00:00+00:00"
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `level` | int | 0=未触发，1=第一级，2=第二级 |
| `first_trigger_price` | float\|null | 第一级触发价格，用于计算第二级 |
| `last_check_date` | str | 最后检查日期 |

- 级别只递增不递减，卖出后重置为 0
- 删除 `state.json` 将重置所有状态

## 扩展新策略

继承 `BaseStrategy` 并实现 `check()` 方法：

```python
from strategy.base import BaseStrategy, SignalResult

class MyStrategy(BaseStrategy):
    def check(self) -> list[SignalResult]:
        results = []
        # 策略逻辑
        results.append(SignalResult(
            strategy_name="my_strategy",
            symbol="SPY",
            signal_type="buy",
            message="买入信号描述",
            details={}
        ))
        return results
```

然后在 `main.py` 中实例化并调用：

```python
my_strategy = MyStrategy(data_source=data_source, ...)
my_results = my_strategy.check()
all_results.extend(my_results)
```
