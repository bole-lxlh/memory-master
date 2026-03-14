from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="memory-master",
    version="1.0.0",
    author="Memory Master Team",
    author_email="memory-master@example.com",
    description="🧠 三层记忆架构 + 向量深度分析，为AI助手打造持久记忆",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/memory-master",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.20.0",
        "sqlite-vec>=0.1.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
        ],
        "embeddings": [
            "sentence-transformers>=2.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "memory-master=memory_master.cli:main",
        ],
    },
)
