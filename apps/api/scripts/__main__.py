"""
允许通过 python -m scripts.seed 运行种子数据脚本
"""
from scripts.seed import run_seed
import asyncio

asyncio.run(run_seed())
