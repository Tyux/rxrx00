# 架构设计

## 模块划分

```
trade_alert/
├── main.py                  # 主入口：串联配置→数据源→策略→推送
├── config.py                # 配置加载（YAML + 环境变量）
├── config.yaml              # 用户配置文件
├── common.py                # 推送服务 & 工具函数
├── logging_config.py        # 日志配置（北京时间）
├── run_local.sh             # 本地运行脚本
├── data/
│   ├── base.py              # BaseDataSource 抽象基类
│   └── yfinance_source.py   # yfinance 实现
├── strategy/
│   ├── base.py              # BaseStrategy 抽象基类 + SignalResult
│   ├── yearly_ma5.py        # 年K线MA5策略
│   └── daily_ma120.py       # 日K线MA120策略 + StateManager
└── .github/workflows/
    └── alert.yml            # GitHub Actions
```

## 核心流程

```
main.py
  │
  ├─ AppConfig(config.yaml + 环境变量)
  │
  ├─ YFinanceSource() ← BaseDataSource
  │
  ├─ YearlyMA5Strategy.check()  ──→ List[SignalResult]
  ├─ DailyMA120Strategy.check() ──→ List[SignalResult]
  │
  ├─ format_results() ──→ title + content
  │
  └─ PushService.send(title, content)
       ├─ PushDeer
       ├─ Bark
       └─ Server酱
```

## 设计原则

- **可插拔**：数据源和策略均通过抽象基类解耦，替换实现只需继承基类
- **配置驱动**：YAML 管理标的和参数，环境变量管理密钥，无需改代码
- **状态持久化**：日K线MA120策略通过 JSON 文件记录触发级别，跨运行保持状态
- **多渠道推送**：统一接口，任一渠道成功即可
