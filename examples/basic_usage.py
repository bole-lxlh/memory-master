#!/usr/bin/env python3
"""
Memory Master 使用示例
"""

from memory_master import MemorySystem, MemoryType


def basic_usage():
    """基础用法示例"""
    print("=" * 60)
    print("🧠 Memory Master - 基础用法示例")
    print("=" * 60)
    
    # 初始化记忆系统
    memory = MemorySystem()
    
    # 1. 记录对话
    print("\n1️⃣ 记录对话")
    m1 = memory.record_conversation(
        content="用户说喜欢喝绿茶，不喜欢咖啡",
        importance="high",
        tags=["preference", "drink"]
    )
    print(f"✅ 记录记忆: {m1.id}")
    print(f"   内容: {m1.content}")
    print(f"   自动提取标签: {m1.tags}")
    
    # 2. 记录任务
    print("\n2️⃣ 记录任务")
    m2 = memory.record(
        content="完成数据分析报告",
        type=MemoryType.TASK,
        importance=0.8,
        tags=["work", "data"]
    )
    print(f"✅ 记录任务: {m2.id}")
    
    # 3. 记录知识
    print("\n3️⃣ 记录知识")
    m3 = memory.record(
        content="Python的列表推导式比for循环更快",
        type=MemoryType.KNOWLEDGE,
        importance=0.6,
        tags=["python", "performance"]
    )
    print(f"✅ 记录知识: {m3.id}")
    
    # 4. 搜索记忆
    print("\n4️⃣ 搜索记忆")
    results = memory.search("绿茶")
    print(f"🔍 搜索'绿茶'找到 {len(results)} 条记忆:")
    for r in results:
        print(f"   - {r.content}")
    
    # 5. 语义搜索
    print("\n5️⃣ 语义搜索")
    results = memory.semantic_search("用户的饮品偏好")
    print(f"🔍 语义搜索找到 {len(results)} 条记忆:")
    for r in results:
        print(f"   - [相似度: {r['similarity']:.2f}] {r['metadata'].get('content', '')[:50]}...")
    
    # 6. 查看统计
    print("\n6️⃣ 查看统计")
    stats = memory.get_stats()
    print(f"📊 记忆统计:")
    print(f"   总计: {stats['total']}")
    print(f"   热记忆: {stats['hot']}")
    print(f"   温记忆: {stats['warm']}")
    print(f"   冷记忆: {stats['cold']}")
    
    print("\n" + "=" * 60)
    print("✅ 示例完成！")
    print("=" * 60)


def advanced_usage():
    """高级用法示例"""
    print("\n" + "=" * 60)
    print("🧠 Memory Master - 高级用法示例")
    print("=" * 60)
    
    # 初始化配置
    memory = MemorySystem(
        hot_memory_size=50,      # 热记忆容量
        warm_memory_days=3,      # 温记忆保留天数
    )
    
    # 批量记录记忆
    print("\n📝 批量记录记忆...")
    memories = [
        ("用户是程序员", MemoryType.KNOWLEDGE, ["profile", "job"]),
        ("用户喜欢Python", MemoryType.KNOWLEDGE, ["preference", "python"]),
        ("用户住在上海", MemoryType.KNOWLEDGE, ["profile", "location"]),
        ("明天下午3点开会", MemoryType.TASK, ["meeting", "schedule"]),
        ("记得买牛奶", MemoryType.TASK, ["shopping", "reminder"]),
    ]
    
    for content, mem_type, tags in memories:
        m = memory.record(content=content, type=mem_type, tags=tags)
        print(f"   ✅ {m.id}: {content[:30]}...")
    
    # 搜索相关记忆
    print("\n🔗 查找相关记忆...")
    # 先获取一个记忆
    results = memory.search("程序员")
    if results:
        target = results[0]
        related = memory.get_related(target.id)
        print(f"   与'{target.content}'相关的记忆:")
        for r in related:
            print(f"      - {r.content}")
    
    # 执行维护
    print("\n🧹 执行记忆维护...")
    memory.maintain()
    print("   ✅ 维护完成")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    basic_usage()
    advanced_usage()
