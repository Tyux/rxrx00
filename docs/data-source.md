# 数据源

## 抽象基类

`data/base.py` 定义了 `BaseDataSource`，所有数据源必须实现三个方法：

```python
class BaseDataSource(ABC):
    @abstractmethod
    def get_kline(self, symbol: str, period: str, interval: str) -> pd.DataFrame:
        """获取K线数据，返回 DataFrame（列：Open, High, Low, Close, Volume）"""

    @abstractmethod
    def get_ma(self, symbol: str, period: str, interval: str, window: int) -> float:
        """获取均线值"""

    @abstractmethod
    def get_current_price(self, symbol: str) -> float:
        """获取当前价格"""
```

## yfinance 实现

`data/yfinance_source.py` 中的 `YFinanceSource` 基于 yfinance 库实现。

### get_kline

调用 `yf.download()` 获取K线数据，自动处理 yfinance 返回的 MultiIndex 列：

```python
result = yf.download(tickers=symbol, period=period, interval=interval, auto_adjust=True, progress=False)
# MultiIndex 列处理
if isinstance(result.columns, pd.MultiIndex):
    result = result.xs(symbol, axis=1, level=0)
```

### get_ma

取最近 N 条 Close 的均值：

```python
ma_value = df["Close"].iloc[-window:].mean()
```

各策略调用时传入的参数：

| 策略 | period | interval | window |
|------|--------|----------|--------|
| 年K线MA5 | `"max"` | `"1y"` | 5 |
| 日K线MA120 | `"1y"` | `"1d"` | 120 |

### get_current_price

取最近 5 天日K的最后一根收盘价：

```python
df = self.get_kline(symbol, period="5d", interval="1d")
price = float(df["Close"].iloc[-1])
```

### 重试机制

所有数据请求通过 `common.py` 中的 `retry_request` 包装，默认重试 3 次：

```python
def retry_request(func, *args, retries=3, delays=(1, 3, 5), **kwargs):
    for i, delay in enumerate(delays[:retries]):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if i < retries - 1:
                time.sleep(delay)
            else:
                return None
```

## 扩展新数据源

继承 `BaseDataSource` 并实现三个方法，然后在 `main.py` 中替换 `YFinanceSource`：

```python
class MyDataSource(BaseDataSource):
    def get_kline(self, symbol, period, interval):
        ...
    def get_ma(self, symbol, period, interval, window):
        ...
    def get_current_price(self, symbol):
        ...
```
