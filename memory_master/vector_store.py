#!/usr/bin/env python3
"""
Memory Master - 记忆大师
向量存储
"""

import sqlite3
import json
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path


class VectorStore:
    """向量数据库存储"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        初始化向量存储
        
        Args:
            db_path: 数据库路径
        """
        if db_path is None:
            import os
            db_path = os.path.expanduser("~/.memory_master/vectors.db")
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS vectors (
                    id TEXT PRIMARY KEY,
                    embedding BLOB,
                    metadata TEXT,
                    created_at TEXT
                )
            """)
            conn.commit()
        finally:
            conn.close()
    
    def add(self, memory_id: str, embedding: List[float], metadata: Dict[str, Any]):
        """
        添加向量
        
        Args:
            memory_id: 记忆ID
            embedding: 嵌入向量
            metadata: 元数据
        """
        from datetime import datetime
        
        # 将向量转换为字节
        embedding_bytes = np.array(embedding, dtype=np.float32).tobytes()
        
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.execute("""
                INSERT OR REPLACE INTO vectors VALUES (?, ?, ?, ?)
            """, (
                memory_id,
                embedding_bytes,
                json.dumps(metadata, ensure_ascii=False),
                datetime.now().isoformat(),
            ))
            conn.commit()
        finally:
            conn.close()
    
    def search(
        self,
        query_embedding: List[float],
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        搜索相似向量
        
        Args:
            query_embedding: 查询向量
            limit: 返回数量
            
        Returns:
            带相似度分数的结果列表
        """
        query_vec = np.array(query_embedding, dtype=np.float32)
        
        conn = sqlite3.connect(str(self.db_path))
        try:
            cursor = conn.execute("SELECT id, embedding, metadata FROM vectors")
            results = []
            
            for row in cursor:
                memory_id = row[0]
                embedding_bytes = row[1]
                metadata = json.loads(row[2]) if row[2] else {}
                
                # 计算余弦相似度
                stored_vec = np.frombuffer(embedding_bytes, dtype=np.float32)
                similarity = self._cosine_similarity(query_vec, stored_vec)
                
                results.append({
                    "id": memory_id,
                    "similarity": float(similarity),
                    "metadata": metadata,
                })
            
            # 按相似度排序
            results.sort(key=lambda x: x["similarity"], reverse=True)
            return results[:limit]
            
        finally:
            conn.close()
    
    def get(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """获取向量"""
        conn = sqlite3.connect(str(self.db_path))
        try:
            row = conn.execute(
                "SELECT embedding, metadata FROM vectors WHERE id = ?",
                (memory_id,)
            ).fetchone()
            
            if row:
                embedding = np.frombuffer(row[0], dtype=np.float32).tolist()
                metadata = json.loads(row[1]) if row[1] else {}
                return {
                    "id": memory_id,
                    "embedding": embedding,
                    "metadata": metadata,
                }
            return None
        finally:
            conn.close()
    
    def delete(self, memory_id: str):
        """删除向量"""
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.execute("DELETE FROM vectors WHERE id = ?", (memory_id,))
            conn.commit()
        finally:
            conn.close()
    
    def count(self) -> int:
        """获取向量数量"""
        conn = sqlite3.connect(str(self.db_path))
        try:
            return conn.execute("SELECT COUNT(*) FROM vectors").fetchone()[0]
        finally:
            conn.close()
    
    def optimize(self):
        """优化数据库"""
        conn = sqlite3.connect(str(self.db_path))
        try:
            conn.execute("VACUUM")
            conn.commit()
        finally:
            conn.close()
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算余弦相似度"""
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return np.dot(vec1, vec2) / (norm1 * norm2)
