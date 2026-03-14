#!/usr/bin/env python3
"""
Memory Master - 记忆大师
核心模块
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import uuid
import json


class MemoryTier(Enum):
    """记忆层级"""
    HOT = "hot"      # 热记忆 - 实时访问
    WARM = "warm"    # 温记忆 - 近期记录
    COLD = "cold"    # 冷记忆 - 历史归档


class MemoryType(Enum):
    """记忆类型"""
    CONVERSATION = "conversation"  # 对话
    TASK = "task"                 # 任务
    KNOWLEDGE = "knowledge"       # 知识
    DECISION = "decision"         # 决策
    EVENT = "event"               # 事件


@dataclass
class Memory:
    """记忆条目"""
    id: str
    content: str
    type: MemoryType
    tier: MemoryTier
    created_at: datetime
    importance: float = 0.5  # 0-1
    tags: List[str] = field(default_factory=list)
    source: Optional[str] = None
    related_memories: List[str] = field(default_factory=list)
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "content": self.content,
            "type": self.type.value,
            "tier": self.tier.value,
            "created_at": self.created_at.isoformat(),
            "importance": self.importance,
            "tags": self.tags,
            "source": self.source,
            "related_memories": self.related_memories,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Memory":
        """从字典创建"""
        return cls(
            id=data["id"],
            content=data["content"],
            type=MemoryType(data["type"]),
            tier=MemoryTier(data["tier"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            importance=data.get("importance", 0.5),
            tags=data.get("tags", []),
            source=data.get("source"),
            related_memories=data.get("related_memories", []),
            metadata=data.get("metadata", {}),
        )


class MemorySystem:
    """记忆系统核心"""
    
    def __init__(
        self,
        storage_path: Optional[str] = None,
        vector_db_path: Optional[str] = None,
        hot_memory_size: int = 100,
        warm_memory_days: int = 7,
    ):
        """
        初始化记忆系统
        
        Args:
            storage_path: 存储路径
            vector_db_path: 向量数据库路径
            hot_memory_size: 热记忆容量
            warm_memory_days: 温记忆保留天数
        """
        from .storage import LayeredStorage
        from .vector_store import VectorStore
        from .processor import MemoryProcessor
        from .analyzer import MemoryAnalyzer
        
        self.storage = LayeredStorage(storage_path, hot_memory_size, warm_memory_days)
        self.vector_store = VectorStore(vector_db_path)
        self.processor = MemoryProcessor()
        self.analyzer = MemoryAnalyzer()
    
    def record(
        self,
        content: str,
        type: MemoryType = MemoryType.CONVERSATION,
        importance: float = 0.5,
        tags: Optional[List[str]] = None,
        source: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Memory:
        """
        记录记忆
        
        Args:
            content: 记忆内容
            type: 记忆类型
            importance: 重要性 (0-1)
            tags: 标签列表
            source: 来源
            metadata: 元数据
            
        Returns:
            创建的记忆对象
        """
        # 确定记忆层级
        tier = self._determine_tier(importance)
        
        # 创建记忆
        memory = Memory(
            id=str(uuid.uuid4()),
            content=content,
            type=type,
            tier=tier,
            created_at=datetime.now(),
            importance=importance,
            tags=tags or [],
            source=source,
            metadata=metadata or {},
        )
        
        # 处理记忆（清洗、摘要）
        memory = self.processor.process(memory)
        
        # 存储记忆
        self.storage.store(memory)
        
        # 生成向量嵌入
        embedding = self._generate_embedding(content)
        if embedding:
            memory.embedding = embedding
            self.vector_store.add(memory.id, embedding, memory.to_dict())
        
        # 分析关联
        related = self.analyzer.find_related(memory, self.storage)
        memory.related_memories = [r.id for r in related]
        
        return memory
    
    def record_conversation(
        self,
        content: str,
        importance: str = "normal",
        **kwargs
    ) -> Memory:
        """
        记录对话（便捷方法）
        
        Args:
            content: 对话内容
            importance: 重要性 (low/normal/high)
        """
        importance_map = {"low": 0.3, "normal": 0.5, "high": 0.8}
        imp_value = importance_map.get(importance, 0.5)
        
        return self.record(
            content=content,
            type=MemoryType.CONVERSATION,
            importance=imp_value,
            **kwargs
        )
    
    def search(
        self,
        query: str,
        type: Optional[MemoryType] = None,
        limit: int = 10,
    ) -> List[Memory]:
        """
        搜索记忆
        
        Args:
            query: 搜索关键词
            type: 记忆类型筛选
            limit: 返回数量限制
            
        Returns:
            记忆列表
        """
        # 先从热记忆和温记忆中搜索
        results = self.storage.search(query, type, limit)
        
        # 如果结果不足，从向量库中语义搜索
        if len(results) < limit:
            query_embedding = self._generate_embedding(query)
            if query_embedding:
                vector_results = self.vector_store.search(query_embedding, limit - len(results))
                # 合并结果（去重）
                existing_ids = {m.id for m in results}
                for vr in vector_results:
                    if vr["id"] not in existing_ids:
                        memory = self.storage.get(vr["id"])
                        if memory:
                            results.append(memory)
        
        return results[:limit]
    
    def semantic_search(
        self,
        query: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        语义搜索
        
        Args:
            query: 搜索查询
            limit: 返回数量
            
        Returns:
            带相似度分数的记忆列表
        """
        query_embedding = self._generate_embedding(query)
        if not query_embedding:
            return []
        
        return self.vector_store.search(query_embedding, limit)
    
    def get_related(self, memory_id: str) -> List[Memory]:
        """
        获取相关记忆
        
        Args:
            memory_id: 记忆ID
            
        Returns:
            相关记忆列表
        """
        memory = self.storage.get(memory_id)
        if not memory:
            return []
        
        related = []
        for related_id in memory.related_memories:
            m = self.storage.get(related_id)
            if m:
                related.append(m)
        
        return related
    
    def get_stats(self) -> Dict[str, Any]:
        """获取记忆统计"""
        return {
            "total": self.storage.count(),
            "hot": self.storage.count_tier(MemoryTier.HOT),
            "warm": self.storage.count_tier(MemoryTier.WARM),
            "cold": self.storage.count_tier(MemoryTier.COLD),
            "vector_count": self.vector_store.count(),
        }
    
    def maintain(self):
        """执行记忆维护（归档、减脂）"""
        self.storage.maintain()
        self.vector_store.optimize()
    
    def _determine_tier(self, importance: float) -> MemoryTier:
        """根据重要性确定记忆层级"""
        if importance >= 0.8:
            return MemoryTier.HOT
        elif importance >= 0.5:
            return MemoryTier.WARM
        else:
            return MemoryTier.COLD
    
    def _generate_embedding(self, text: str) -> Optional[List[float]]:
        """生成文本嵌入向量"""
        # 这里使用简单的哈希模拟，实际应使用sentence-transformers等
        # 返回一个固定维度的向量
        import hashlib
        
        # 使用哈希生成伪嵌入（实际应用中使用真实嵌入模型）
        hash_val = hashlib.md5(text.encode()).hexdigest()
        # 生成64维向量
        embedding = []
        for i in range(0, len(hash_val), 2):
            val = int(hash_val[i:i+2], 16) / 255.0
            embedding.append(val)
        
        # 扩展到128维
        embedding = embedding * 2
        
        return embedding[:128]
