#!/usr/bin/env python3
"""
环境自检脚本：
1. 输出关键依赖版本
2. 检查 GPU/CPU 可用性
3. 运行一次 Ray 任务验证分布式运行时
"""

import json
import platform
import sys
from typing import Any, Dict

import ray
import torch
from transformers import AutoTokenizer


def collect_env() -> Dict[str, Any]:
    """汇总环境信息，方便构建日志归档"""
    info = {
        "python": sys.version.replace("\n", " "),
        "platform": platform.platform(),
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "cuda_device_count": torch.cuda.device_count(),
        "ray": ray.__version__,
    }
    if torch.cuda.is_available():
        info["gpu_name"] = torch.cuda.get_device_name(0)
    return info


def tiny_ray_job() -> Dict[str, Any]:
    """提交一个最小 Ray 任务，验证 Actor 调度"""

    @ray.remote
    def ping(idx: int) -> str:
        return f"ray-task-{idx}"

    refs = [ping.remote(i) for i in range(4)]
    return {"ray_tasks": ray.get(refs)}


def tokenizer_check() -> Dict[str, Any]:
    """快速检查 transformers 是否正常"""
    tokenizer = AutoTokenizer.from_pretrained("hf-internal-testing/llama-tokenizer")
    encoded = tokenizer("hello world")
    return {"test_tokens": encoded["input_ids"][:5]}


if __name__ == "__main__":
    ray.init(ignore_reinit_error=True)
    report = {
        "environment": collect_env(),
        "ray": tiny_ray_job(),
        "transformers": tokenizer_check(),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
