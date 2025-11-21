# 阶段性验收指标与里程碑标准
## Milestone Acceptance Criteria

---

## 验收总则

### 验收原则
1. **可运行性**: 所有代码必须能成功运行，无致命错误
2. **可复现性**: 提供完整的运行命令和预期输出
3. **文档完整性**: 每个阶段必须有对应的文档说明
4. **指标量化**: 所有验收标准必须是可量化、可测量的

### 验收流程
每个里程碑完成后，需提交：
1. **代码与配置文件**（提交到 Git）
2. **运行日志**（截图或文本文件）
3. **验收清单**（Checklist 填写完成）
4. **问题记录**（遇到的问题及解决方案）

---

## 里程碑 1：基础设施搭建

### M1.1 Docker 容器化环境 (Week 1)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| 镜像构建成功率 | 100% | `docker build` 命令无错误退出 |
| 镜像大小 | < 10GB | `docker images` 查看镜像大小 |
| 基础依赖安装 | PyTorch, Ray, Transformers 全部可用 | 运行 `check_env.py` 无报错 |
| GPU 识别（如有） | `torch.cuda.is_available()` 返回 True | 运行 Python 测试脚本 |
| 镜像推送成功 | 镜像可从仓库拉取 | `docker pull <your-image>` 成功 |

#### 验收脚本示例

```python
# check_env.py
import torch
import ray
import transformers

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Ray version: {ray.__version__}")
print(f"Transformers version: {transformers.__version__}")

# 测试简单的 GPU 操作（如有 GPU）
if torch.cuda.is_available():
    x = torch.randn(3, 3).cuda()
    print(f"GPU test passed: {x.device}")
```

#### 交付清单
- [ ] `Dockerfile.base` 文件
- [ ] `check_env.py` 脚本及运行日志
- [ ] Docker Hub / 镜像仓库链接
- [ ] 环境说明文档 (ENVIRONMENT.md)

#### 加分项
- [ ] 多阶段构建优化镜像大小
- [ ] 使用 Docker Compose 编排多容器
- [ ] 配置镜像扫描（如 Trivy）

---

### M1.2 Kubernetes 集群部署 (Week 2)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| 集群启动成功 | `kubectl cluster-info` 正常输出 | 执行命令查看集群状态 |
| KubeRay Operator 运行 | Operator Pod 状态为 Running | `kubectl get pods -n kuberay` |
| RayCluster 部署成功 | Head 和 Worker Pods 全部 Running | `kubectl get rayclusters` |
| Ray Dashboard 可访问 | 浏览器能打开 Dashboard UI | 访问 http://localhost:8265 |
| 测试任务成功 | 提交的测试任务能正常执行 | Ray Dashboard 显示任务完成 |

#### 验收脚本示例

```python
# test_ray_cluster.py
import ray

ray.init(address="auto")

@ray.remote
def hello_ray():
    return "Hello from Ray Cluster!"

# 提交 10 个任务
futures = [hello_ray.remote() for _ in range(10)]
results = ray.get(futures)

print(f"Tasks completed: {len(results)}")
print(f"Sample result: {results[0]}")
```

#### 交付清单
- [ ] `k8s/raycluster-basic.yaml` 配置文件
- [ ] KubeRay Operator 部署文档
- [ ] Ray Dashboard 访问截图
- [ ] `test_ray_cluster.py` 及运行日志
- [ ] 集群资源配置说明

#### 加分项
- [ ] 配置 Ray Autoscaler 自动扩缩容
- [ ] 使用 Helm Chart 管理部署
- [ ] 配置 Ingress 对外暴露服务

---

## 里程碑 2：分布式训练流水线

### M2.1 数据准备与训练脚本 (Week 3)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| 数据集加载成功 | 至少 5000 条训练样本 | 打印 `len(dataset)` |
| 数据预处理正确 | Tokenization 无错误 | 检查 token 长度分布 |
| 模型加载成功 | Qwen2.5-0.5B 成功加载 | 打印模型参数量 |
| LoRA 配置正确 | Trainable params < 1% | 打印可训练参数比例 |
| 训练脚本可运行 | Colab 上至少完成 1 epoch | 保存训练日志 |

#### 验收脚本示例

```python
# validate_data.py
from datasets import load_dataset

dataset = load_dataset("your_dataset")
print(f"Total samples: {len(dataset['train'])}")

# 检查数据格式
sample = dataset['train'][0]
print(f"Sample keys: {sample.keys()}")
print(f"Sample content: {sample}")
```

#### 训练效果验收标准

| 指标 | 最低标准 | 优秀标准 |
|------|---------|---------|
| Training Loss | < 2.0 | < 1.5 |
| Loss 下降趋势 | 持续下降 | 快速收敛 |
| 训练速度 | > 1 samples/sec | > 5 samples/sec |
| 显存占用 | < 6GB | < 4GB |

#### 交付清单
- [ ] `data/preprocess.py` 数据处理脚本
- [ ] `train/train_lora.py` 训练脚本
- [ ] Colab Notebook 链接（包含完整运行记录）
- [ ] 数据集统计报告
- [ ] 训练日志（包含 Loss 曲线图）

#### 加分项
- [ ] 数据增强策略
- [ ] 多种数据集对比实验
- [ ] WandB / TensorBoard 可视化

---

### M2.2 K8s 分布式训练 (Week 4)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| 训练镜像构建 | 镜像大小 < 12GB | `docker images` |
| PVC 创建成功 | PVC 状态为 Bound | `kubectl get pvc` |
| RayJob 提交成功 | Job 状态变为 Succeeded | `kubectl get rayjobs` |
| 模型权重保存 | PVC 中存在 checkpoint 文件 | 进入 Pod 查看 `/models` 目录 |
| 训练完整性 | 完成所有指定 epoch | 检查日志中的 epoch 计数 |

#### 验收脚本示例

```bash
# verify_training.sh
#!/bin/bash

echo "=== Checking PVC ==="
kubectl get pvc model-storage

echo "=== Checking RayJob ==="
kubectl get rayjobs

echo "=== Checking Model Files ==="
POD=$(kubectl get pods -l job-name=rayjob-sft -o jsonpath='{.items[0].metadata.name}')
kubectl exec $POD -- ls -lh /models/checkpoints
```

#### 性能指标

| 指标 | CPU 模式 | GPU 模式 |
|------|---------|---------|
| 训练时长（1 epoch） | < 30 分钟 | < 5 分钟 |
| 资源利用率 | CPU > 80% | GPU > 60% |
| 内存占用 | < 8GB | < 10GB |

#### 交付清单
- [ ] `Dockerfile.train`
- [ ] `k8s/pvc-model-storage.yaml`
- [ ] `k8s/rayjob-sft.yaml`
- [ ] 训练完整日志
- [ ] 模型权重文件（或下载链接）
- [ ] 训练性能报告

#### 加分项
- [ ] 多 Worker 分布式训练
- [ ] Checkpoint 自动保存策略
- [ ] 训练中断恢复机制

---

## 里程碑 3：模型推理服务

### M3.1 vLLM 推理引擎 (Week 5)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| vLLM 服务启动 | 进程正常运行 | `ps aux | grep vllm` |
| 模型加载成功 | 日志显示 "model loaded" | 查看启动日志 |
| API 响应正常 | HTTP 200 状态码 | `curl` 测试 |
| 推理结果正确 | 生成文本符合预期 | 人工评估 |
| LoRA 权重加载 | 使用微调后的模型 | 对比推理结果差异 |

#### 验收脚本示例

```python
# test_vllm_api.py
import requests
import json

url = "http://localhost:8000/v1/completions"
payload = {
    "model": "Qwen2.5-0.5B-Instruct",
    "prompt": "你好，请介绍一下自己",
    "max_tokens": 100,
    "temperature": 0.7
}

response = requests.post(url, json=payload)
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
```

#### 推理质量验收

| 测试用例 | 验收标准 |
|---------|---------|
| 基础对话 | 回复连贯，无乱码 |
| 指令遵循 | 能理解并执行简单指令 |
| 中文支持 | 中文生成流畅 |
| 上下文理解 | 多轮对话保持一致性 |

#### 交付清单
- [ ] `Dockerfile.serve`
- [ ] `inference/test_vllm_api.py`
- [ ] `inference/merge_lora.py`（如需要）
- [ ] 推理测试结果（包含示例对话）
- [ ] 模型效果评估报告

#### 加分项
- [ ] 流式输出 (Streaming)
- [ ] 批量推理优化
- [ ] 多 LoRA Adapter 动态切换

---

### M3.2 K8s 推理服务部署 (Week 6)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| Deployment 部署成功 | Pod 状态 Running | `kubectl get deployments` |
| Service 创建成功 | 分配 ClusterIP/NodePort | `kubectl get svc` |
| API 外部可访问 | 从集群外访问成功 | `curl` 测试 |
| 健康检查通过 | Liveness/Readiness Probe 正常 | `kubectl describe pod` |
| 负载均衡有效 | 多副本流量分配 | 压测观察流量分布 |

#### 性能验收标准

| 指标 | 最低标准 | 优秀标准 |
|------|---------|---------|
| 首 Token 延迟 (TTFT) | < 1s | < 500ms |
| 生成速度 (Throughput) | > 10 tokens/sec | > 50 tokens/sec |
| 并发请求数 (QPS) | > 5 | > 20 |
| P99 延迟 | < 5s | < 2s |
| 请求成功率 | > 95% | > 99% |

#### 压测验收脚本

```bash
# load_test.sh
#!/bin/bash

echo "=== Starting Load Test ==="

# 使用 hey 进行压测
hey -n 1000 -c 10 -m POST \
  -H "Content-Type: application/json" \
  -d '{"model":"Qwen2.5-0.5B-Instruct","prompt":"你好","max_tokens":50}' \
  http://localhost:8000/v1/completions

echo "=== Load Test Completed ==="
```

#### 交付清单
- [ ] `k8s/deployment-vllm.yaml`
- [ ] `k8s/service-vllm.yaml`
- [ ] 压测报告（包含 QPS、延迟、吞吐量）
- [ ] API 使用文档
- [ ] 调用示例代码（Python, curl, JavaScript）

#### 加分项
- [ ] HPA (Horizontal Pod Autoscaler) 配置
- [ ] Prometheus 监控接入
- [ ] 访问日志记录与分析

---

## 里程碑 4：集成测试与优化

### M4.1 端到端测试 (Week 7)

#### 验收指标

| 指标项 | 标准 | 验证方法 |
|-------|------|---------|
| 完整流程测试 | 数据→训练→推理 全链路通过 | 运行自动化测试脚本 |
| 模型版本管理 | 至少保存 2 个版本 | 查看 PVC 目录结构 |
| 故障恢复测试 | Pod 重启后服务正常 | 手动删除 Pod 观察恢复 |
| 资源清理验证 | `kubectl delete` 后无残留 | 检查资源列表 |

#### E2E 测试脚本

```python
# test_e2e.py
import subprocess
import time
import requests

def test_training():
    """测试训练流程"""
    print("Step 1: Submit training job")
    subprocess.run(["kubectl", "apply", "-f", "k8s/rayjob-sft.yaml"], check=True)

    # 等待训练完成
    print("Waiting for training to complete...")
    time.sleep(300)  # 假设训练需要 5 分钟

    # 验证 checkpoint
    result = subprocess.run(
        ["kubectl", "exec", "raycluster-head-xxxxx", "--", "ls", "/models/checkpoints"],
        capture_output=True, text=True
    )
    assert "checkpoint" in result.stdout, "Checkpoint not found!"
    print("✓ Training completed")

def test_serving():
    """测试推理服务"""
    print("Step 2: Test inference API")
    response = requests.post(
        "http://localhost:8000/v1/completions",
        json={"prompt": "Test", "max_tokens": 10}
    )
    assert response.status_code == 200, "API request failed!"
    print("✓ Inference API working")

if __name__ == "__main__":
    test_training()
    test_serving()
    print("=== E2E Test Passed ===")
```

#### 交付清单
- [ ] `test/test_e2e.py` 端到端测试脚本
- [ ] 测试执行报告
- [ ] 故障恢复测试文档
- [ ] 资源配置优化建议

---

### M4.2 性能优化与监控 (Week 7)

#### 验收指标

| 指标项 | 基线（优化前） | 目标（优化后） |
|-------|--------------|--------------|
| 推理延迟 | 2s | < 1s |
| GPU 利用率 | 40% | > 70% |
| 内存使用 | 12GB | < 10GB |
| 吞吐量 | 10 QPS | > 20 QPS |

#### 优化项清单

| 优化项 | 实施方案 | 预期提升 |
|-------|---------|---------|
| vLLM 参数调优 | 调整 `--max-num-seqs` | 吞吐量 +30% |
| Batch Size 优化 | 增大 batch size | 延迟 -20% |
| KV Cache 管理 | 配置 `--gpu-memory-utilization` | 内存 -15% |
| 模型量化 | 使用 INT8/FP16 | 推理速度 +50% |

#### 监控指标

```yaml
# 关键监控指标
metrics:
  infrastructure:
    - cpu_utilization
    - memory_usage
    - gpu_utilization
    - disk_io

  application:
    - request_count
    - request_latency_p50
    - request_latency_p99
    - error_rate

  business:
    - tokens_generated_per_second
    - active_users
    - model_version
```

#### 交付清单
- [ ] 性能优化报告（对比优化前后）
- [ ] 监控 Dashboard 配置
- [ ] 性能调优参数清单
- [ ] 资源使用分析报告

---

## 里程碑 5：文档与项目总结

### M5.1 文档完善 (Week 8)

#### 验收指标

| 文档类型 | 完成标准 | 检查项 |
|---------|---------|-------|
| README.md | 包含项目简介、快速开始、架构图 | 至少 1000 字 |
| DEPLOYMENT.md | 详细部署步骤，可按步骤复现 | 包含完整命令 |
| API_DOCS.md | API 接口说明，包含请求/响应示例 | 至少 3 个示例 |
| TROUBLESHOOTING.md | 常见问题及解决方案 | 至少 5 个问题 |
| ARCHITECTURE.md | 架构设计说明 | 包含架构图 |

#### 文档质量标准
- **完整性**: 覆盖所有核心功能
- **准确性**: 命令和代码可直接运行
- **可读性**: 逻辑清晰，格式规范
- **可维护性**: 易于更新和扩展

#### 交付清单
- [ ] README.md
- [ ] DEPLOYMENT.md
- [ ] API_DOCS.md
- [ ] TROUBLESHOOTING.md
- [ ] ARCHITECTURE.md (已有)
- [ ] DEVELOPMENT_TIMELINE.md (已有)
- [ ] MILESTONE_CRITERIA.md (本文档)

---

### M5.2 项目展示 (Week 8)

#### 验收指标

| 交付物 | 标准 | 格式 |
|-------|------|------|
| Demo 视频 | 5-10 分钟，展示完整流程 | MP4, 1080p |
| 技术 PPT | 15-20 页，架构+实现+结果 | PDF / PPTX |
| 博客文章 | 2000+ 字，技术深度讲解 | Markdown |
| GitHub 仓库 | 代码整洁，文档完整 | 公开/私有 |

#### Demo 视频内容大纲
1. 项目背景与目标 (1 分钟)
2. 架构设计讲解 (2 分钟)
3. 训练流程演示 (2 分钟)
4. 推理服务演示 (2 分钟)
5. 监控与管理展示 (1 分钟)
6. 总结与展望 (1 分钟)

#### 交付清单
- [ ] Demo 视频（上传到 YouTube / B站）
- [ ] 技术 PPT
- [ ] 技术博客文章
- [ ] GitHub 仓库链接
- [ ] 项目总结报告

---

## 综合评分标准

### 评分维度

| 维度 | 权重 | 评分标准 |
|------|------|---------|
| 功能完整性 | 30% | 所有模块均可运行，功能符合预期 |
| 技术深度 | 25% | 理解原理，能解释技术选型理由 |
| 工程质量 | 20% | 代码规范，架构合理，可维护性好 |
| 文档完善度 | 15% | 文档齐全，描述清晰，易于复现 |
| 创新性 | 10% | 有独特的优化或扩展 |

### 评分细则

#### 优秀 (90-100 分)
- 所有里程碑全部达标
- 至少完成 50% 的加分项
- 有原创性的优化或创新
- 文档详尽，代码质量高
- Demo 展示专业且流畅

#### 良好 (80-89 分)
- 所有里程碑达标
- 完成 20% 的加分项
- 功能完整，性能合格
- 文档完整，代码规范
- Demo 展示清晰

#### 及格 (70-79 分)
- 核心里程碑达标（M1-M4）
- 基本功能可运行
- 文档基本完整
- 能说明技术实现

#### 不及格 (< 70 分)
- 关键里程碑未达标
- 核心功能无法运行
- 文档缺失严重

---

## 常见问题与解决方案

### Q1: 训练 Loss 不收敛怎么办？
**排查步骤**:
1. 检查数据质量（是否有噪声）
2. 调整学习率（降低 10 倍试试）
3. 增加训练步数
4. 检查模型配置（LoRA rank 是否太小）

### Q2: K8s Pod 一直 Pending？
**排查步骤**:
1. 检查资源配额：`kubectl describe pod <pod-name>`
2. 查看 Node 资源：`kubectl top nodes`
3. 检查镜像拉取：`kubectl get events`

### Q3: vLLM 推理速度慢？
**优化方向**:
1. 增大 `--max-num-seqs`
2. 调整 `--gpu-memory-utilization`
3. 使用模型量化（FP16/INT8）
4. 检查 GPU 利用率

### Q4: 如何验证使用了微调后的模型？
**验证方法**:
1. 对比微调前后的推理结果
2. 在训练数据相关的 prompt 上测试
3. 查看模型加载日志，确认路径正确

---

## 附录：验收模板

### 阶段验收报告模板

```markdown
# 里程碑 X 验收报告

## 基本信息
- 阶段名称: [填写]
- 计划完成时间: [填写]
- 实际完成时间: [填写]
- 负责人: [填写]

## 验收清单
- [ ] 指标 1: [描述] - [通过/未通过]
- [ ] 指标 2: [描述] - [通过/未通过]
- ...

## 交付物列表
1. [文件名 / 链接]
2. ...

## 问题记录
| 问题描述 | 严重程度 | 解决方案 | 状态 |
|---------|---------|---------|------|
| [问题1] | 高/中/低 | [方案] | 已解决/进行中 |

## 改进建议
1. [建议1]
2. [建议2]

## 下一步计划
1. [任务1]
2. [任务2]
```

---

## 总结

本文档提供了项目各阶段的详细验收标准。每个里程碑都设置了明确的、可量化的指标，确保项目按质按量完成。

**关键验收原则**:
1. **可运行**: 所有代码都能跑起来
2. **可验证**: 所有指标都能测量
3. **可复现**: 所有步骤都能重现
4. **可维护**: 代码和文档质量高

在面试中展示此项目时，突出以下要点：
- **完整的工程化流程**（从开发到部署）
- **量化的验收标准**（体现工程严谨性）
- **详细的问题解决记录**（展示问题解决能力）
- **性能优化的具体数据**（体现技术深度）

祝项目顺利完成！
