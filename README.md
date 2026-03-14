# Memory Master - 记忆大师

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> 🧠 三层记忆架构 + 向量深度分析，为AI助手打造持久记忆

[English](README_EN.md) | [中文](README.md)

## ✨ 特性

- 📝 **全量记录** - 自动记录所有对话和事件
- 🔗 **智能关联** - 语义分析发现记忆间关联
- 🎯 **分层存储** - 热/温/冷三层记忆架构
- 🔍 **向量检索** - 基于语义相似度的记忆搜索
- 🔄 **自动维护** - 定时归档和记忆减脂
- 📊 **可视化** - 记忆统计和洞察报告

## 🏗️ 架构

```
记忆大师 (Memory Master)
┌─────────────────────────────────────────┐
│           应用层 (Application)           │
│  ├─ 对话记录    ├─ 事件追踪              │
│  ├─ 任务记忆    ├─ 知识积累              │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│           处理层 (Processing)            │
│  ├─ 数据清洗    ├─ 智能摘要              │
│  ├─ 语义关联    ├─ 向量索引              │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│           存储层 (Storage)               │
│  ├─ 热记忆(Hot)  ├─ 实时访问             │
│  ├─ 温记忆(Warm) ├─ 近期记录             │
│  ├─ 冷记忆(Cold) ├─ 历史归档             │
│  └─ 向量库       ├─ 语义检索             │
└─────────────────────────────────────────┘
```

## 🚀 快速开始

### 安装

```bash
pip install memory-master
```

### 基础用法

```python
from memory_master import MemorySystem

# 初始化记忆系统
memory = MemorySystem()

# 记录对话
memory.record_conversation(
    content="用户要求明天提醒开会",
    importance="high"
)

# 搜索记忆
results = memory.search("开会提醒")
for result in results:
    print(f"找到记忆: {result.content}")

# 获取相关记忆
related = memory.get_related("会议")
```

### 高级用法

```python
from memory_master import MemorySystem, MemoryTier

# 配置记忆系统
memory = MemorySystem(
    hot_memory_size=100,      # 热记忆容量
    warm_memory_days=7,       # 温记忆保留天数
    vector_db_path="./vectors.db"
)

# 记录带标签的记忆
memory.record(
    content="用户喜欢喝绿茶",
    tags=["preference", "food"],
    tier=MemoryTier.HOT
)

# 语义搜索
results = memory.semantic_search("用户的饮食偏好")
```

## 📁 项目结构

```
memory-master/
├── memory_master/         # 核心代码
│   ├── __init__.py
│   ├── core.py           # 记忆系统核心
│   ├── storage.py        # 分层存储
│   ├── vector_store.py   # 向量数据库
│   ├── processor.py      # 记忆处理器
│   ├── analyzer.py       # 关联分析器
│   └── cli.py            # 命令行工具
├── tests/                # 测试
├── docs/                 # 文档
├── examples/             # 示例
├── README.md
├── LICENSE
└── setup.py
```

## 🛠️ 核心概念

### 记忆分层

| 层级 | 说明 | 存储位置 | 访问速度 |
|------|------|----------|----------|
| **Hot** | 实时记忆，当前对话 | 内存 | ⚡ 最快 |
| **Warm** | 近期记忆，近7天 | SQLite | 🚀 快 |
| **Cold** | 历史归档 | 文件 | 📁 慢 |
| **Vector** | 语义向量 | 向量库 | 🔍 检索 |

### 记忆类型

```python
from memory_master import MemoryType

MemoryType.CONVERSATION    # 对话记忆
MemoryType.TASK           # 任务记忆
MemoryType.KNOWLEDGE      # 知识记忆
MemoryType.DECISION       # 决策记忆
MemoryType.EVENT          # 事件记忆
```

## 📖 文档

- [快速入门](docs/quickstart.md)
- [架构设计](docs/architecture.md)
- [API文档](docs/api.md)
- [最佳实践](docs/best-practices.md)

## 🤝 贡献

欢迎提交Issue和PR！

## 📄 许可证

[MIT](LICENSE) © 2026 Memory Master Contributors
