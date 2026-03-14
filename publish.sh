#!/bin/bash
# Memory Master GitHub 仓库创建和发布脚本

echo "🚀 Memory Master 发布脚本"
echo "=========================="

# 1. 创建GitHub仓库（需要先在GitHub上手动创建或使用gh CLI）
echo ""
echo "📋 步骤1: 创建GitHub仓库"
echo "请访问 https://github.com/new 创建仓库"
echo "仓库名: memory-master"
echo "描述: 🧠 三层记忆架构 + 向量深度分析，为AI助手打造持久记忆"
echo "选择: Public + Add README + Add .gitignore (Python)"
echo ""
read -p "按回车继续..."

# 2. 添加远程仓库
echo ""
echo "📋 步骤2: 添加远程仓库"
echo "运行: git remote add origin https://github.com/YOUR_USERNAME/memory-master.git"
echo ""
read -p "输入你的GitHub用户名: " USERNAME
git remote add origin https://github.com/$USERNAME/memory-master.git

# 3. 推送代码
echo ""
echo "📋 步骤3: 推送代码"
git branch -M main
git push -u origin main

# 4. 创建标签
echo ""
echo "📋 步骤4: 创建版本标签"
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# 5. 安装构建工具
echo ""
echo "📋 步骤5: 安装构建工具"
pip install build twine

# 6. 构建包
echo ""
echo "📋 步骤6: 构建Python包"
python -m build

# 7. 上传到PyPI
echo ""
echo "📋 步骤7: 上传到PyPI"
echo "请先注册PyPI账号: https://pypi.org/account/register/"
echo "然后运行: python -m twine upload dist/*"
echo ""
read -p "按回车继续上传..."
python -m twine upload dist/*

echo ""
echo "✅ 发布完成！"
echo "GitHub: https://github.com/$USERNAME/memory-master"
echo "PyPI: https://pypi.org/project/memory-master/"
