#!/usr/bin/env python3
"""
Memory Master - 记忆大师
命令行接口
"""

import click
from datetime import datetime
from . import MemorySystem, MemoryType


@click.group()
@click.option('--storage-path', help='存储路径')
@click.pass_context
def cli(ctx, storage_path):
    """🧠 记忆大师 - 智能记忆管理系统"""
    ctx.ensure_object(dict)
    ctx.obj['memory'] = MemorySystem(storage_path=storage_path)


@cli.command()
@click.argument('content')
@click.option('-t', '--type', default='conversation', help='记忆类型')
@click.option('-i', '--importance', default='normal', help='重要性: low/normal/high')
@click.option('--tag', multiple=True, help='标签')
@click.pass_context
def record(ctx, content, type, importance, tag):
    """记录记忆"""
    memory_system = ctx.obj['memory']
    
    importance_map = {'low': 0.3, 'normal': 0.5, 'high': 0.8}
    imp_value = importance_map.get(importance, 0.5)
    
    try:
        mem_type = MemoryType(type)
    except ValueError:
        click.echo(f"❌ 无效的记忆类型: {type}")
        return
    
    memory = memory_system.record(
        content=content,
        type=mem_type,
        importance=imp_value,
        tags=list(tag)
    )
    
    click.echo(f"✅ 记忆已记录")
    click.echo(f"ID: {memory.id}")
    click.echo(f"内容: {memory.content[:50]}...")
    click.echo(f"标签: {', '.join(memory.tags)}")


@cli.command()
@click.argument('query')
@click.option('-l', '--limit', default=10, help='返回数量')
@click.pass_context
def search(ctx, query, limit):
    """搜索记忆"""
    memory_system = ctx.obj['memory']
    
    results = memory_system.search(query, limit=limit)
    
    if not results:
        click.echo("📭 未找到相关记忆")
        return
    
    click.echo(f"🔍 找到 {len(results)} 条记忆:\n")
    
    for i, memory in enumerate(results, 1):
        click.echo(f"{i}. [{memory.type.value}] {memory.content[:60]}...")
        click.echo(f"   时间: {memory.created_at.strftime('%Y-%m-%d %H:%M')}")
        click.echo(f"   标签: {', '.join(memory.tags[:5])}")
        click.echo()


@cli.command()
@click.argument('query')
@click.option('-l', '--limit', default=10, help='返回数量')
@click.pass_context
def semantic(ctx, query, limit):
    """语义搜索"""
    memory_system = ctx.obj['memory']
    
    results = memory_system.semantic_search(query, limit=limit)
    
    if not results:
        click.echo("📭 未找到相关记忆")
        return
    
    click.echo(f"🔍 语义搜索找到 {len(results)} 条记忆:\n")
    
    for i, result in enumerate(results, 1):
        metadata = result['metadata']
        similarity = result['similarity']
        click.echo(f"{i}. [相似度: {similarity:.2f}] {metadata.get('content', '')[:60]}...")
        click.echo()


@cli.command()
@click.pass_context
def stats(ctx):
    """查看统计"""
    memory_system = ctx.obj['memory']
    
    stats = memory_system.get_stats()
    
    click.echo("📊 记忆统计")
    click.echo(f"  总记忆数: {stats['total']}")
    click.echo(f"  热记忆: {stats['hot']}")
    click.echo(f"  温记忆: {stats['warm']}")
    click.echo(f"  冷记忆: {stats['cold']}")
    click.echo(f"  向量数: {stats['vector_count']}")


@cli.command()
@click.pass_context
def maintain(ctx):
    """执行记忆维护"""
    memory_system = ctx.obj['memory']
    
    click.echo("🧹 执行记忆维护...")
    memory_system.maintain()
    click.echo("✅ 维护完成")


def main():
    """入口函数"""
    cli()


if __name__ == '__main__':
    main()
