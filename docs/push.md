# 推送服务

## 支持渠道

| 渠道 | 环境变量 | 说明 |
|------|---------|------|
| PushDeer | `PUSHDEER_SENDKEY` | 跨平台推送，基于 pypushdeer 库 |
| Bark | `BARK_KEY` | iOS 推送，值为完整 URL（如 `https://api.day.app/yourkey`） |
| Server酱 | `SERVERCHAN_KEY` | 微信推送，值为 SendKey |

## 实现方式

`common.py` 中的 `PushService` 类：

```python
class PushService:
    def __init__(self, push_channels: Dict[str, str]):
        # channels 格式: {"pushdeer": "key1", "bark": "url2", ...}

    def send(self, title: str, content: str) -> bool:
        # 向所有配置的渠道发送，任一成功即返回 True
```

### PushDeer

```python
from pypushdeer import PushDeer
pushdeer = PushDeer(pushkey=push_key)
pushdeer.send_text(title, desp=content)
```

### Bark

```python
import requests
url = f"{bark_url}/{title}/{content}"
requests.get(url, timeout=10)
```

### Server酱

```python
import requests
url = f"https://sctapi.ftqq.com/{sendkey}.send"
requests.post(url, data={"title": title, "desp": content}, timeout=10)
```

## 配置方式

1. 在 `config.yaml` 中启用渠道：

```yaml
push_channels:
  - pushdeer
  - bark
```

2. 通过环境变量设置密钥：

```bash
export PUSHDEER_SENDKEY="your_key"
export BARK_KEY="https://api.day.app/your_key"
```

3. GitHub Actions 中在仓库 Settings → Secrets 添加对应 Secret

## 消息格式

### 有信号

```
🔔 交易提醒: AAPL buy, META add_position

🔔 AAPL 价格低于MA120的15%！
当前 150.23，MA120 180.50，偏离 -16.77%
行业：科技
建议买入：投入总资金的 4%
（5 家公司，每家 4%）
```

### 无信号

```
📊 交易监控: 暂无信号

  SPY 年K未碰到MA5。当前 580.12，MA5 510.30，偏离 +13.68%
  AAPL 价格正常。当前 195.00，MA120 180.50，偏离 8.03%
```
