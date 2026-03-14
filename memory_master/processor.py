#!/usr/bin/env python3
"""
Memory Master - 记忆大师
记忆处理器
"""

import re
from typing import List
from .core import Memory


class MemoryProcessor:
    """记忆处理器"""
    
    def process(self, memory: Memory) -> Memory:
        """
        处理记忆
        
        包括：
        1. 内容清洗
        2. 提取关键词
        3. 生成摘要
        """
        # 清洗内容
        memory.content = self._clean_content(memory.content)
        
        # 提取关键词作为标签
        keywords = self._extract_keywords(memory.content)
        memory.tags = list(set(memory.tags + keywords))
        
        return memory
    
    def _clean_content(self, content: str) -> str:
        """清洗内容"""
        # 去除多余空白
        content = re.sub(r'\s+', ' ', content)
        # 去除首尾空白
        content = content.strip()
        return content
    
    def _extract_keywords(self, content: str) -> List[str]:
        """提取关键词"""
        # 简单的关键词提取（基于词频）
        import re
        from collections import Counter
        
        # 分词（简化版）
        words = re.findall(r'\b[a-zA-Z\u4e00-\u9fa5]+\b', content.lower())
        
        # 过滤停用词
        stop_words = {'的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '这些', '那些', '这个', '那个', '之', '与', '及', '等', '或', '但', '而', '因', '于', '则', '即', '若', '虽', '乃', '既', '以', '所', '被', '把', '给', '让', '向', '往', '从', '自', '由', '当', '到', '为', '给', '对', '关于', '由于', '根据', '按照', '通过', '经过', '随着', '为了', '为着', '除了', '除开', '除去', '有关', '相关', '涉及', '至于', '就是', '即', '便', '即使', '即便', '哪怕', '尽管', '不管', '无论', '不要', '不能', '不会', '不可', '不得', '不必', '不用', '应该', '应当', '应', '该', '须', '必须', '必要', '需要', '得', '需', '须得', '别', '不要', '勿', '毋', '莫', '不', '没', '没有', '未', '无', '非', '勿', '别', '甭', '不必', '未必', '也许', '或许', '大概', '大约', '约', '差不多', '几乎', '简直', '根本', '决', '绝对', '完全', '都', '全', '总', '统统', '通共', '通通', '一律', '一般', '一样', '似的', '似乎', '好像', '仿佛', '比方', '比如', '例如', '譬如', '像', '如', '若', '比如', '比如说', '例如', '譬如', '举例来说', '举例', '举例说明', '说明', '表明', '表示', '表现', '体现', '显示', '展示', '展现', '呈现', '浮现', '涌现', '出现', '显现', '显露', '暴露', '揭露', '揭示', '昭示', '明示', '暗示', '表示', '表达', '表述', '表明', '表现', '体现', '显示', '展示', '展现', '呈现', '浮现', '涌现', '出现', '显现', '显露', '暴露', '揭露', '揭示', '昭示', '明示', '暗示'}
        
        filtered_words = [w for w in words if w not in stop_words and len(w) > 1]
        
        # 统计词频
        word_counts = Counter(filtered_words)
        
        # 返回前5个关键词
        return [word for word, _ in word_counts.most_common(5)]
    
    def generate_summary(self, memories: List[Memory], max_length: int = 200) -> str:
        """
        生成记忆摘要
        
        Args:
            memories: 记忆列表
            max_length: 最大长度
            
        Returns:
            摘要文本
        """
        if not memories:
            return ""
        
        # 简单摘要：合并内容并截断
        contents = [m.content for m in memories[:5]]  # 取前5条
        summary = " | ".join(contents)
        
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        return summary
