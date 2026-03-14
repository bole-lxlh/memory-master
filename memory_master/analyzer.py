#!/usr/bin/env python3
"""
Memory Master - 记忆大师
记忆关联分析器
"""

from typing import List
from .core import Memory


class MemoryAnalyzer:
    """记忆关联分析器"""
    
    def find_related(
        self,
        memory: Memory,
        storage,
        max_related: int = 5,
    ) -> List[Memory]:
        """
        查找相关记忆
        
        Args:
            memory: 目标记忆
            storage: 存储层
            max_related: 最大相关数量
            
        Returns:
            相关记忆列表
        """
        related = []
        
        # 1. 基于标签匹配
        tag_matches = self._find_by_tags(memory, storage)
        related.extend(tag_matches)
        
        # 2. 基于内容相似度
        content_matches = self._find_by_content(memory, storage)
        for m in content_matches:
            if m.id not in [r.id for r in related]:
                related.append(m)
        
        # 3. 基于时间接近
        time_matches = self._find_by_time(memory, storage)
        for m in time_matches:
            if m.id not in [r.id for r in related]:
                related.append(m)
        
        # 按相关性排序并限制数量
        related = self._rank_by_relevance(memory, related)
        return related[:max_related]
    
    def _find_by_tags(self, memory: Memory, storage) -> List[Memory]:
        """基于标签查找"""
        matches = []
        
        # 搜索包含相同标签的记忆
        for tag in memory.tags:
            results = storage.search(tag, limit=10)
            for result in results:
                if result.id != memory.id and tag in result.tags:
                    matches.append(result)
        
        return matches
    
    def _find_by_content(self, memory: Memory, storage) -> List[Memory]:
        """基于内容查找"""
        matches = []
        
        # 提取关键词并搜索
        keywords = memory.content.split()[:5]  # 取前5个词
        for keyword in keywords:
            if len(keyword) > 2:  # 只搜索长度大于2的词
                results = storage.search(keyword, limit=5)
                for result in results:
                    if result.id != memory.id:
                        matches.append(result)
        
        return matches
    
    def _find_by_time(self, memory: Memory, storage) -> List[Memory]:
        """基于时间查找"""
        from datetime import timedelta
        
        matches = []
        
        # 查找时间接近的记忆（前后1小时）
        time_window = timedelta(hours=1)
        
        # 这里简化处理，实际应该查询存储层
        # 获取所有记忆并筛选
        all_memories = []  # storage.get_all()
        
        for m in all_memories:
            if m.id != memory.id:
                time_diff = abs((m.created_at - memory.created_at).total_seconds())
                if time_diff <= time_window.total_seconds():
                    matches.append(m)
        
        return matches
    
    def _rank_by_relevance(self, target: Memory, candidates: List[Memory]) -> List[Memory]:
        """按相关性排序"""
        scored = []
        
        for candidate in candidates:
            score = 0
            
            # 标签匹配加分
            common_tags = set(target.tags) & set(candidate.tags)
            score += len(common_tags) * 10
            
            # 类型相同加分
            if target.type == candidate.type:
                score += 5
            
            # 重要性加分
            score += candidate.importance * 10
            
            scored.append((candidate, score))
        
        # 按分数排序
        scored.sort(key=lambda x: x[1], reverse=True)
        return [m for m, _ in scored]
    
    def analyze_patterns(self, memories: List[Memory]) -> dict:
        """
        分析记忆模式
        
        Args:
            memories: 记忆列表
            
        Returns:
            模式分析结果
        """
        from collections import Counter
        
        if not memories:
            return {}
        
        # 统计标签
        all_tags = []
        for m in memories:
            all_tags.extend(m.tags)
        tag_counts = Counter(all_tags)
        
        # 统计类型
        type_counts = Counter(m.type.value for m in memories)
        
        # 统计时间分布
        hours = [m.created_at.hour for m in memories]
        hour_counts = Counter(hours)
        
        return {
            "top_tags": tag_counts.most_common(10),
            "type_distribution": dict(type_counts),
            "active_hours": dict(hour_counts.most_common(5)),
            "total_memories": len(memories),
        }
