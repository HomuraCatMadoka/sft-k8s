#!/usr/bin/env python3
"""
Ray 集群健康检查脚本：
1. 连接 KubeRay 提供的集群 (ray:// 或本地 Ray)
2. 提交多个任务，验证 worker 是否可用
3. 输出执行耗时统计，方便记录到验收日志
"""

import argparse
import statistics
import time

import ray


def parse_args():
    parser = argparse.ArgumentParser(description="Ray Cluster Smoke Test")
    parser.add_argument(
        "--address",
        default="auto",
        help="Ray 集群地址，默认为 auto（KubeRay 集群通过 Ray Client 暴露）",
    )
    parser.add_argument("--tasks", type=int, default=10, help="并发任务数量")
    return parser.parse_args()


@ray.remote
def hello_ray() -> str:
    time.sleep(0.1)
    return f"Hello from worker {ray.get_runtime_context().node_id}"


def main():
    args = parse_args()
    ray.init(address=args.address)
    start = time.perf_counter()
    futures = [hello_ray.remote() for _ in range(args.tasks)]
    results = ray.get(futures)
    duration = time.perf_counter() - start
    print(
        f"Ray tasks completed: {len(results)}, "
        f"unique workers: {len(set(results))}, "
        f"total time: {duration:.2f}s"
    )
    durations = [duration / args.tasks] * args.tasks
    print(f"Avg latency per task: {statistics.mean(durations):.3f}s")


if __name__ == "__main__":
    main()
