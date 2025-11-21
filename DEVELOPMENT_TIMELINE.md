# 开发 Timeline 与里程碑计划
## Cloud-Native LLM SFT & Serving Pipeline Development Plan

---

## 项目总览

**项目周期**: 8 周
**开发模式**: 敏捷迭代（每周一个 Sprint）
**团队规模**: 1-2 人（个人/小团队项目）
**风险缓冲**: 预留 1 周用于问题修复和文档完善

---

## 开发路线图 (Roadmap)

```
Week 1-2: 基础设施搭建 (Infrastructure Setup)
   ↓
Week 3-4: 分布式训练流水线 (Training Pipeline)
   ↓
Week 5-6: 模型推理服务 (Inference Service)
   ↓
Week 7: 集成测试与优化 (Integration & Optimization)
   ↓
Week 8: 文档完善与项目总结 (Documentation & Review)
```

---

## 阶段一：基础设施搭建 (Week 1-2)

### Week 1: Docker 容器化与本地环境

#### 主要任务
1. **环境准备** (Day 1-2)
   - 安装 Docker Desktop
   - 安装 Minikube
   - 安装 kubectl CLI
   - 配置本地开发环境（VSCode + 扩展）

2. **基础镜像构建** (Day 3-4)
   - 编写 `Dockerfile.base`
     - 基于 `rayproject/ray:2.9.0-py310-gpu`
     - 安装 PyTorch 2.1.0 + CUDA 11.8
     - 安装 transformers, peft, datasets
   - 测试镜像构建与运行
   - 推送镜像到 Docker Hub / 私有仓库

3. **验证环境** (Day 5)
   - 在容器内运行简单的 PyTorch 程序
   - 验证 GPU 可见性（如本地有 GPU）
   - 编写环境检查脚本 `check_env.py`

#### 交付物
- `Dockerfile.base`
- `docker-compose.yml`（可选，用于本地测试）
- 镜像推送证明（Docker Hub 链接或截图）
- 环境检查脚本及运行日志

---

### Week 2: Kubernetes 集群与 KubeRay 部署

#### 主要任务
1. **Minikube 集群启动** (Day 1-2)
   - 启动本地 K8s 集群
     ```bash
     minikube start --driver=docker --cpus=4 --memory=8192 --disk-size=40g
     ```
   - 验证集群状态：`kubectl cluster-info`
   - 配置 kubectl context

2. **安装 KubeRay Operator** (Day 2-3)
   - 通过 Helm 安装 KubeRay
     ```bash
     helm repo add kuberay https://ray-project.github.io/kuberay-helm/
     helm install kuberay-operator kuberay/kuberay-operator --version 1.0.0
     ```
   - 验证 Operator 运行状态

3. **部署第一个 RayCluster** (Day 3-5)
   - 编写 `raycluster-basic.yaml`
     - 定义 Head Node: 2 CPU, 4Gi 内存
     - 定义 Worker Node: 2 副本，各 2 CPU
   - 部署并验证：
     ```bash
     kubectl apply -f k8s/raycluster-basic.yaml
     kubectl get pods -l ray.io/cluster=raycluster-basic
     ```
   - 访问 Ray Dashboard
     ```bash
     kubectl port-forward svc/raycluster-basic-head-svc 8265:8265
     ```

4. **测试分布式任务** (Day 5)
   - 编写简单的 Ray 测试脚本 `test_ray.py`
   - 提交 Ray Job 到集群
   - 在 Dashboard 中查看任务执行情况

#### 交付物
- `k8s/raycluster-basic.yaml`
- KubeRay Operator 部署文档
- Ray Dashboard 访问截图
- 测试脚本及执行日志

---

## 阶段二：分布式训练流水线 (Week 3-4)

### Week 3: 数据准备与训练脚本开发

#### 主要任务
1. **数据集准备** (Day 1-2)
   - 选择指令微调数据集
     - 推荐：`tatsu-lab/alpaca` 或 `BELLE` 中文数据集
     - 数据量：5K-10K 样本（适合快速迭代）
   - 编写数据预处理脚本 `preprocess.py`
     - 数据清洗
     - 格式转换（转为 HuggingFace Dataset 格式）
   - 上传到持久化存储（PVC）

2. **LoRA 微调脚本开发** (Day 2-4)
   - 编写 `train_lora.py`
     - 加载 Qwen2.5-0.5B 基座模型
     - 配置 LoRA 参数（r=8, alpha=16）
     - 使用 Trainer API
   - 在 Google Colab 上验证训练流程
     - 确保代码能成功运行 1 个 epoch
     - 验证 Loss 下降趋势

3. **Ray Train 集成** (Day 4-5)
   - 将训练脚本改造为 Ray Train 格式
     - 使用 `TorchTrainer`
     - 配置 `ScalingConfig`（模拟分布式）
   - 本地测试 Ray Train 任务提交

#### 交付物
- `data/preprocess.py`
- `train/train_lora.py`
- `train/ray_train_job.py`
- Colab Notebook 链接（包含训练日志）
- 数据集说明文档

---

### Week 4: K8s 上的分布式训练

#### 主要任务
1. **训练镜像构建** (Day 1)
   - 编写 `Dockerfile.train`
     - 继承自 base 镜像
     - 复制训练脚本
     - 配置入口点
   - 构建并推送镜像

2. **PVC 配置** (Day 1-2)
   - 创建 PersistentVolumeClaim
     ```yaml
     # k8s/pvc-model-storage.yaml
     apiVersion: v1
     kind: PersistentVolumeClaim
     metadata:
       name: model-storage
     spec:
       accessModes: [ReadWriteMany]
       resources:
         requests:
           storage: 20Gi
     ```
   - 挂载到 Ray Cluster

3. **RayJob 配置与提交** (Day 2-4)
   - 编写 `rayjob-sft.yaml`
     - 指定训练镜像
     - 配置资源请求（CPU 模式：4 CPU；GPU 模式：1 GPU）
     - 挂载数据和模型存储
   - 提交训练任务
     ```bash
     kubectl apply -f k8s/rayjob-sft.yaml
     ```
   - 监控训练进度
     - 通过 Ray Dashboard 查看资源使用
     - 通过 kubectl logs 查看训练日志

4. **模型保存与验证** (Day 4-5)
   - 确保 checkpoint 保存到 PVC
   - 导出最终模型权重
   - 本地加载模型测试推理效果

#### 交付物
- `Dockerfile.train`
- `k8s/pvc-model-storage.yaml`
- `k8s/rayjob-sft.yaml`
- 训练日志（包含 Loss 曲线）
- 模型权重文件（保存在 PVC）

---

## 阶段三：模型推理服务 (Week 5-6)

### Week 5: vLLM 推理引擎集成

#### 主要任务
1. **vLLM 环境配置** (Day 1-2)
   - 编写 `Dockerfile.serve`
     - 基于 `vllm/vllm-openai:latest`
     - 安装必要依赖
   - 测试 vLLM 启动命令
     ```bash
     vllm serve Qwen/Qwen2.5-0.5B-Instruct \
       --max-model-len 2048 \
       --gpu-memory-utilization 0.8
     ```

2. **本地推理测试** (Day 2-3)
   - 在 Docker 容器中启动 vLLM 服务
   - 编写推理测试脚本 `test_inference.py`
     - 使用 OpenAI 兼容 API 格式
     - 发送测试请求
   - 验证推理结果质量

3. **LoRA 权重加载** (Day 3-5)
   - 研究 vLLM LoRA Adapter 加载方法
   - 编写模型合并脚本（可选）
     ```python
     from peft import PeftModel
     base_model = AutoModelForCausalLM.from_pretrained("Qwen2.5-0.5B")
     model = PeftModel.from_pretrained(base_model, "lora_checkpoint")
     model = model.merge_and_unload()
     model.save_pretrained("merged_model")
     ```
   - 测试加载微调后的模型

#### 交付物
- `Dockerfile.serve`
- `inference/test_inference.py`
- `inference/merge_lora.py`（如需要）
- 推理效果测试报告

---

### Week 6: K8s 推理服务部署

#### 主要任务
1. **K8s Deployment 配置** (Day 1-2)
   - 编写 `deployment-vllm.yaml`
     ```yaml
     apiVersion: apps/v1
     kind: Deployment
     metadata:
       name: vllm-service
     spec:
       replicas: 1
       template:
         spec:
           containers:
           - name: vllm
             image: your-repo/vllm-serve:latest
             resources:
               limits:
                 nvidia.com/gpu: 1  # 如有 GPU
             volumeMounts:
             - name: model-storage
               mountPath: /models
     ```
   - 配置环境变量和启动参数

2. **Service 与 Ingress** (Day 2-3)
   - 创建 K8s Service
     ```yaml
     # k8s/service-vllm.yaml
     apiVersion: v1
     kind: Service
     metadata:
       name: vllm-api
     spec:
       type: NodePort
       ports:
       - port: 8000
         targetPort: 8000
       selector:
         app: vllm-service
     ```
   - 配置端口转发或 Ingress（可选）

3. **压力测试** (Day 3-5)
   - 使用 `locust` 或 `hey` 进行压测
     ```bash
     hey -n 1000 -c 10 -m POST \
       -H "Content-Type: application/json" \
       -d '{"prompt":"你好", "max_tokens":100}' \
       http://localhost:8000/v1/completions
     ```
   - 记录 QPS、延迟、吞吐量指标
   - 调优参数（如 `--max-num-seqs`）

4. **API 文档与示例** (Day 5)
   - 编写 API 使用文档
   - 提供 curl、Python、JavaScript 调用示例

#### 交付物
- `k8s/deployment-vllm.yaml`
- `k8s/service-vllm.yaml`
- 压测报告（包含性能指标）
- API 使用文档

---

## 阶段四：集成测试与优化 (Week 7)

### Week 7: 端到端测试与性能优化

#### 主要任务
1. **完整流水线测试** (Day 1-2)
   - 从数据准备到模型部署的端到端验证
   - 编写自动化测试脚本
   - 验证模型版本管理

2. **监控与日志** (Day 2-3)
   - 配置 Prometheus 监控（可选）
   - 收集关键指标：
     - GPU 利用率
     - 推理延迟 (P50/P99)
     - 请求成功率
   - 配置日志聚合

3. **性能优化** (Day 3-5)
   - 优化 vLLM 启动参数
   - 调整 K8s 资源配额
   - 测试不同 batch size 的影响
   - 比较 CPU vs GPU 推理性能

4. **故障恢复测试** (Day 5)
   - 测试 Pod 重启恢复
   - 测试 Node 故障场景
   - 验证数据持久化

#### 交付物
- 端到端测试脚本
- 性能优化报告
- 监控 Dashboard 截图
- 故障恢复测试文档

---

## 阶段五：文档与项目总结 (Week 8)

### Week 8: 文档完善与项目展示

#### 主要任务
1. **技术文档完善** (Day 1-3)
   - 完善 README.md
   - 编写部署指南 (DEPLOYMENT.md)
   - 编写故障排查指南 (TROUBLESHOOTING.md)
   - 更新架构图和流程图

2. **代码清理与注释** (Day 3-4)
   - 代码规范检查（使用 black, flake8）
   - 添加必要的代码注释
   - 编写单元测试（可选）

3. **Demo 视频录制** (Day 4-5)
   - 录制完整流程演示视频（5-10分钟）
   - 准备 PPT 讲解材料
   - 编写项目总结博客

4. **GitHub 仓库优化** (Day 5)
   - 添加 LICENSE
   - 配置 .gitignore
   - 添加 Issue/PR 模板
   - 配置 GitHub Actions CI（可选）

#### 交付物
- 完整的项目文档
- Demo 视频
- 技术博客文章
- GitHub 仓库（公开或私有）

---

## 风险管理与应对策略

### 高风险项
1. **GPU 资源不足**
   - 缓解措施：使用 Google Colab Pro / AWS SageMaker Studio Lab
   - 替代方案：改用 CPU 模式，降低模型规模

2. **K8s 环境问题**
   - 缓解措施：准备详细的故障排查文档
   - 替代方案：使用 kind 或 k3s 替代 Minikube

3. **模型效果不佳**
   - 缓解措施：准备多个数据集，调整超参数
   - 替代方案：使用预训练好的 instruct 模型

### 时间缓冲
- 每个阶段预留 20% 的时间作为缓冲
- Week 7-8 可根据进度调整优先级

---

## 资源需求清单

### 硬件资源
- 本地开发机：16GB+ 内存，50GB+ 磁盘空间
- GPU（可选）：至少 8GB 显存（如 RTX 3060）
- 云端资源：Google Colab / AWS 免费额度

### 软件环境
- Docker Desktop
- Minikube / kind
- kubectl CLI
- Helm 3
- Python 3.10+

### 外部依赖
- Docker Hub 账号（公开镜像）
- Hugging Face 账号（模型下载）
- GitHub 账号（代码托管）

---

## 项目检查清单 (Checklist)

在每个阶段结束时，确认以下检查点：

### 阶段一完成标准
- [x] Docker 镜像成功构建并推送 ✅
- [x] Minikube 集群正常运行 ✅
- [x] KubeRay Operator 正常工作 ✅
- [x] Ray Dashboard 可以访问 ✅
- [x] 至少完成一次测试任务提交 ✅

### 阶段二完成标准
- [ ] 数据集成功加载
- [ ] 训练脚本在 Colab 上验证通过
- [ ] RayJob 成功提交并完成
- [ ] 模型权重保存到 PVC
- [ ] Loss 曲线显示收敛趋势

### 阶段三完成标准
- [ ] vLLM 服务成功启动
- [ ] 推理 API 正常响应
- [ ] 微调模型成功加载
- [ ] 推理结果符合预期
- [ ] 通过压力测试

### 阶段四完成标准
- [ ] 端到端测试通过
- [ ] 关键指标记录完整
- [ ] 至少完成一轮性能优化
- [ ] 故障恢复机制验证

### 阶段五完成标准
- [ ] 所有文档完整且可读
- [ ] 代码清晰且有注释
- [ ] Demo 视频录制完成
- [ ] GitHub 仓库整洁

---

## 参考资源

### 官方文档
- [Ray Documentation](https://docs.ray.io/)
- [KubeRay Documentation](https://docs.ray.io/en/latest/cluster/kubernetes/index.html)
- [vLLM Documentation](https://docs.vllm.ai/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)

### 教程与博客
- Ray Train 快速入门
- vLLM PagedAttention 论文
- LoRA 原理详解

### 社区支持
- Ray Slack Community
- Kubernetes Slack
- Hugging Face Forums
