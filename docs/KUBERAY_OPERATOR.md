# KubeRay Operator 部署与验证指南

## 1. 安装步骤
```bash
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm repo update

kubectl create namespace ray-system
helm install kuberay-operator kuberay/kuberay-operator \
  --namespace ray-system \
  --version 1.0.0
```

## 2. 验证 Operator
```bash
kubectl get pods -n ray-system
kubectl describe deployment kuberay-operator -n ray-system
```

若 Pod 均为 Running，则 Operator 正常。

## 3. 部署 RayCluster
```bash
kubectl apply -f k8s/raycluster-basic.yaml
kubectl get pods -l ray.io/cluster=raycluster-basic
```

## 4. 访问 Ray Dashboard
```bash
kubectl port-forward svc/raycluster-basic-head-svc 8265:8265
# 浏览器访问 http://localhost:8265
```

## 5. 提交测试任务
```bash
python tests/test_ray.py --address ray://localhost:10001
```

记录命令输出即可作为验收日志。
