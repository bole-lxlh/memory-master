#!/usr/bin/env python3
"""
Memory Master - 记忆大师
分层存储实现
"""

import sqlite3
import json
import os
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from .core import Memory, MemoryTier, MemoryType


class LayeredStorage:
    """分层存储管理"""
    
    def __init__(
        self,
        base_path: Optional[str] = None,
        hot_size: int = 100,
        warm_days: int = 7,
    ):
        """
        初始化分层存储
        
        Args:
            base_path: 基础存储路径
            hot_size: 热记忆最大数量
            warm_days: 温记忆保留天数
        """
        if base_path is None:
            base_path = os.path.expanduser("~/.memory_master")
        
        self.base_path = Path(base_path)
        self.hot_size = hot_size
        self.warm_days = warm_days
        
        # 创建存储目录
        self.hot_path = self.base_path / "hot"
        self.warm_path = self.base_path / "warm.db"
        self.cold_path = self.base_path / "cold"
        
        self.hot_path.mkdir(parents=True, exist_ok=True)
        self.cold_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化温记忆数据库
        self._init_warm_db()
        
        # 热记忆缓存
        self._hot_cache: Dict[str, Memory] = {}
        self._load_hot_cache()
    
    def _init_warm_db(self):
        """初始化温记忆数据库"""
        with self._get_warm_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    type TEXT,
                    tier TEXT,
                    created_at TEXT,
                    importance REAL,
                    tags TEXT,
                    source TEXT,
                    related_memories TEXT,
                    metadata TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_created ON memories(created_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_type ON memories(type)")
    
    @contextmanager
    def _get_warm_conn(self):
        """获取温记忆数据库连接"""
        conn = sqlite3.connect(str(self.warm_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
    
    def store(self, memory: Memory):
        """存储记忆"""
        if memory.tier == MemoryTier.HOT:
            self._store_hot(memory)
        elif memory.tier == MemoryTier.WARM:
            self._store_warm(memory)
        else:  # COLD
            self._store_cold(memory)
    
    def _store_hot(self, memory: Memory):
        """存储到热记忆"""
        # 检查容量
        if len(self._hot_cache) >= self.hot_size:
            # 移除最不重要的记忆
            self._evict_oldest_hot()
        
        # 存入缓存
        self._hot_cache[memory.id] = memory
        
        # 持久化到文件
        memory_file = self.hot_path / f"{memory.id}.json"
        with open(memory_file, 'w', encoding='utf-8') as f:
            json.dump(memory.to_dict(), f, ensure_ascii=False, indent=2)
    
    def _store_warm(self, memory: Memory):
        """存储到温记忆"""
        with self._get_warm_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO memories VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                memory.id,
                memory.content,
                memory.type.value,
                memory.tier.value,
                memory.created_at.isoformat(),
                memory.importance,
                json.dumps(memory.tags),
                memory.source,
                json.dumps(memory.related_memories),
                json.dumps(memory.metadata),
            ))
    
    def _store_cold(self, memory: Memory):
        """存储到冷记忆"""
        # 按日期分目录
        date_dir = self.cold_path / memory.created_at.strftime("%Y/%m")
        date_dir.mkdir(parents=True, exist_ok=True)
        
        memory_file = date_dir / f"{memory.id}.json"
        with open(memory_file, 'w', encoding='utf-8') as f:
            json.dump(memory.to_dict(), f, ensure_ascii=False, indent=2)
    
    def get(self, memory_id: str) -> Optional[Memory]:
        """获取记忆"""
        # 先查热记忆
        if memory_id in self._hot_cache:
            return self._hot_cache[memory_id]
        
        # 查温记忆
        memory = self._get_from_warm(memory_id)
        if memory:
            return memory
        
        # 查冷记忆
        return self._get_from_cold(memory_id)
    
    def _get_from_warm(self, memory_id: str) -> Optional[Memory]:
        """从温记忆获取"""
        with self._get_warm_conn() as conn:
            row = conn.execute(
                "SELECT * FROM memories WHERE id = ?", (memory_id,)
            ).fetchone()
            
            if row:
                return self._row_to_memory(row)
        return None
    
    def _get_from_cold(self, memory_id: str) -> Optional[Memory]:
        """从冷记忆获取"""
        # 遍历冷记忆目录
        for date_dir in self.cold_path.rglob("*/"):
            memory_file = date_dir / f"{memory_id}.json"
            if memory_file.exists():
                with open(memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return Memory.from_dict(data)
        return None
    
    def search(
        self,
        query: str,
        type: Optional[MemoryType] = None,
        limit: int = 10,
    ) -> List[Memory]:
        """搜索记忆"""
        results = []
        
        # 搜索热记忆
        for memory in self._hot_cache.values():
            if query.lower() in memory.content.lower():
                if type is None or memory.type == type:
                    results.append(memory)
        
        # 搜索温记忆
        with self._get_warm_conn() as conn:
            sql = "SELECT * FROM memories WHERE content LIKE ?"
            params = [f"%{query}%"]
            
            if type:
                sql += " AND type = ?"
                params.append(type.value)
            
            sql += f" LIMIT {limit}"
            
            rows = conn.execute(sql, params).fetchall()
            for row in rows:
                memory = self._row_to_memory(row)
                if memory.id not in {m.id for m in results}:
                    results.append(memory)
        
        return results[:limit]
    
    def count(self) -> int:
        """获取总记忆数"""
        return (
            len(self._hot_cache) +
            self.count_tier(MemoryTier.WARM) +
            self.count_tier(MemoryTier.COLD)
        )
    
    def count_tier(self, tier: MemoryTier) -> int:
        """获取指定层级的记忆数"""
        if tier == MemoryTier.HOT:
            return len(self._hot_cache)
        elif tier == MemoryTier.WARM:
            with self._get_warm_conn() as conn:
                return conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        else:  # COLD
            return len(list(self.cold_path.rglob("*.json")))
    
    def maintain(self):
        """执行维护（归档、清理）"""
        # 将超过warm_days的温记忆归档到冷记忆
        cutoff = datetime.now() - timedelta(days=self.warm_days)
        
        with self._get_warm_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM memories WHERE created_at < ?",
                (cutoff.isoformat(),)
            ).fetchall()
            
            for row in rows:
                memory = self._row_to_memory(row)
                memory.tier = MemoryTier.COLD
                self._store_cold(memory)
                conn.execute("DELETE FROM memories WHERE id = ?", (memory.id,))
        
        # 清理热记忆（保留最重要的）
        if len(self._hot_cache) > self.hot_size:
            sorted_memories = sorted(
                self._hot_cache.values(),
                key=lambda m: (m.importance, m.created_at),
                reverse=True
            )
            keep_ids = {m.id for m in sorted_memories[:self.hot_size]}
            
            for memory_id in list(self._hot_cache.keys()):
                if memory_id not in keep_ids:
                    del self._hot_cache[memory_id]
    
    def _load_hot_cache(self):
        """加载热记忆缓存"""
        for memory_file in self.hot_path.glob("*.json"):
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    memory = Memory.from_dict(data)
                    self._hot_cache[memory.id] = memory
            except Exception:
                pass
    
    def _evict_oldest_hot(self):
        """移除最旧的热记忆"""
        if not self._hot_cache:
            return
        
        oldest = min(self._hot_cache.values(), key=lambda m: m.created_at)
        del self._hot_cache[oldest.id]
        
        memory_file = self.hot_path / f"{oldest.id}.json"
        if memory_file.exists():
            memory_file.unlink()
    
    def _row_to_memory(self, row: sqlite3.Row) -> Memory:
        """数据库行转Memory对象"""
        return Memory(
            id=row["id"],
            content=row["content"],
            type=MemoryType(row["type"]),
            tier=MemoryTier(row["tier"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            importance=row["importance"],
            tags=json.loads(row["tags"]) if row["tags"] else [],
            source=row["source"],
            related_memories=json.loads(row["related_memories"]) if row["related_memories"] else [],
            metadata=json.loads(row["metadata"]) if row["metadata"] else {},
        )
