# 🎉 Memory Master v1.0.0 发布说明

## 🧠 什么是记忆大师？

Memory Master（记忆大师）是一个为AI助手设计的三层记忆架构系统，提供持久化、智能化的记忆管理能力。

## ✨ 核心特性

### 三层记忆架构
- 🔥 **Hot Memory (热记忆)** - 内存缓存，实时访问
- 🌡️ **Warm Memory (温记忆)** - SQLite存储，近期记录
- ❄️ **Cold Memory (冷记忆)** - 文件归档，历史记录

### 智能功能
- 🔍 **语义搜索** - 基于向量相似度的记忆检索
- 🔗 **智能关联** - 自动发现记忆间的关联
- 🏷️ **自动标签** - 关键词提取和标签生成
- 🧹 **自动维护** - 定时归档和记忆减脂

## 🚀 快速开始

```bash
pip install memory-master
```

```python
from memory_master import MemorySystem

memory = MemorySystem()
memory.record(content="用户喜欢Python")
results = memory.search("Python")
```

## 📦 安装

```bash
pip install memory-master
```

## 📖 文档

- [README](README.md)
- [使用示例](examples/basic_usage.py)

## 🏗️ 架构

```
┌─────────────────────────────────────┐
│         Application Layer           │
├─────────────────────────────────────┤
│         Processing Layer            │
│  ├─ Data Cleaning                   │
│  ├─ Keyword Extraction              │
│  └─ Semantic Analysis               │
├─────────────────────────────────────┤
│          Storage Layer              │
│  ├─ Hot (Memory)                    │
│  ├─ Warm (SQLite)                   │
│  ├─ Cold (Files)                    │
│  └─ Vector (Embeddings)             │
└─────────────────────────────────────┘
```

## 📝 变更日志

### v1.0.0 (2026-03-14)
- ✨ 初始版本发布
- 🏗️ 实现三层记忆架构
- 🔍 添加语义搜索功能
- 🔗 添加记忆关联分析
- 🛠️ 添加命令行工具

## 🤝 贡献

欢迎提交Issue和PR！

## 📄 许可证

MIT License

## 🔗 链接

- GitHub: https://github.com/yourusername/memory-master
- PyPI: https://pypi.org/project/memory-master/
