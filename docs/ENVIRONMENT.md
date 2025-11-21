# 环境搭建说明

## 1. 先决条件
- macOS/Linux，16GB+ RAM
- 已安装 Docker Desktop (20.10+)、Minikube (v1.30+)、kubectl (v1.28+)

## 2. 镜像构建
```bash
# 构建基础镜像
docker build -f docker/Dockerfile.base -t ray-llm/base:latest .

# 可选择推送到仓库
docker tag ray-llm/base:latest <your-registry>/ray-llm:base
docker push <your-registry>/ray-llm:base
```

## 3. 环境自检
```bash
docker compose run --rm ray-dev python scripts/check_env.py
```

确保输出中 `cuda_available`, `ray_tasks`, `test_tokens` 均正常。
