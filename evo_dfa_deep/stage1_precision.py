"""
Evo-DFA 精度提升 - 阶段1
快速优化：学习率 + 反馈权重初始化
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import random
import json
from datetime import datetime

# 设置随机种子
def set_seed(seed=42):
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

set_seed(42)

# 生成测试数据
def generate_test_data(n_samples=1000):
    X = torch.randn(n_samples, 784)
    y = torch.randint(0, 10, (n_samples,))
    return X, y

X_train, y_train = generate_test_data(2000)
X_test, y_test = generate_test_data(500)

train_dataset = TensorDataset(X_train, y_train)
test_dataset = TensorDataset(X_test, y_test)
train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=64)


class DeepDFANetwork(nn.Module):
    """简化版DFA网络（用于测试）"""
    
    def __init__(self, layer_sizes, activation='relu'):
        super().__init__()
        self.layers = nn.ModuleList()
        self.activations = []
        
        for i in range(len(layer_sizes) - 1):
            self.layers.append(nn.Linear(layer_sizes[i], layer_sizes[i+1]))
        
        self.activation = activation
        if activation == 'relu':
            self.act_fn = nn.ReLU()
        elif activation == 'tanh':
            self.act_fn = nn.Tanh()
        
        # 初始化反馈权重
        self.feedback_weights = nn.ParameterList([
            nn.Parameter(torch.randn(layer_sizes[i+1], layer_sizes[-1]) * 0.1)
            for i in range(len(layer_sizes) - 1)
        ])
    
    def forward(self, x, targets=None):
        activations = [x]
        
        for i, layer in enumerate(self.layers):
            x = layer(x)
            if i < len(self.layers) - 1:
                x = self.act_fn(x)
            activations.append(x)
        
        return activations[-1], activations
    
    def get_dfa_gradients(self, error, activations):
        """计算DFA梯度"""
        grads = []
        
        for i in range(len(self.layers) - 1, -1, -1):
            # DFA反馈: B @ error
            feedback = self.feedback_weights[i] @ error
            # 链式法则: 需要考虑激活函数的导数
            if i > 0:
                # 简化的BP through activation
                grad_input = activations[i] * (1 - activations[i])  # tanh导数
                feedback = feedback * grad_input
            # 权重梯度
            grad_w = activations[i].unsqueeze(1) @ feedback.unsqueeze(0)
            grads.insert(0, grad_w)
        
        return grads


class DFATrainer:
    """DFA训练器"""
    
    def __init__(self, model, lr=0.01, feedback_lr=0.001, momentum=0.9):
        self.model = model
        self.lr = lr
        self.feedback_lr = feedback_lr
        self.momentum = momentum
        
        # 优化器
        self.optimizer = optim.SGD(model.parameters(), lr=lr, momentum=momentum)
        self.feedback_optimizer = optim.Adam(model.feedback_weights, lr=feedback_lr)
    
    def train_epoch(self, train_loader):
        self.model.train()
        total_loss = 0
        correct = 0
        total = 0
        
        for X, y in train_loader:
            # 前向
            output, activations = self.model(X)
            
            # 计算误差
            error = torch.zeros_like(output)
            error.scatter_(1, y.unsqueeze(1), 1.0)
            error = output - error
            
            # DFA梯度
            grads = self.model.get_dfa_gradients(error, activations)
            
            # 应用梯度
            with torch.no_grad():
                for i, (layer, grad) in enumerate(zip(self.model.layers, grads)):
                    layer.weight -= self.lr * grad
                    if layer.bias is not None:
                        layer.bias -= self.lr * grad.sum(dim=0) * 0.1
            
            # 更新反馈权重
            self.feedback_optimizer.step()
            self.feedback_optimizer.zero_grad()
            
            # 统计
            pred = output.argmax(dim=1)
            correct += (pred == y).sum().item()
            total += y.size(0)
            total_loss += nn.functional.cross_entropy(output, y).item()
        
        return total_loss / len(train_loader), correct / total
    
    def evaluate(self, test_loader):
        self.model.eval()
        correct = 0
        total = 0
        
        with torch.no_grad():
            for X, y in test_loader:
                output, _ = self.model(X)
                pred = output.argmax(dim=1)
                correct += (pred == y).sum().item()
                total += y.size(0)
        
        return correct / total


def run_precision_test():
    """运行精度测试"""
    
    print("=" * 70)
    print("Evo-DFA Precision Enhancement - Stage 1")
    print("=" * 70)
    
    configs = [
        {"name": "2-layer", "layers": [784, 512, 10]},
        {"name": "4-layer", "layers": [784, 512, 256, 10]},
        {"name": "8-layer", "layers": [784, 512, 256, 128, 64, 32, 16, 10]},
    ]
    
    results = {}
    
    for config in configs:
        print(f"\n[{config['name']}] Testing...")
        
        # 创建模型（使用优化后的配置）
        model = DeepDFALayerOptimized(config['layers'], activation='tanh')
        
        # 创建训练器（优化后的LR）
        trainer = OptimizedDFATrainer(model, lr=0.02, feedback_lr=0.005, momentum=0.9)
        
        # 训练
        best_acc = 0
        for epoch in range(50):
            train_loss, train_acc = trainer.train_epoch(train_loader)
            test_acc = trainer.evaluate(test_loader)
            
            if test_acc > best_acc:
                best_acc = test_acc
            
            if (epoch + 1) % 10 == 0:
                print(f"  Epoch {epoch+1}: Train={train_acc:.2%}, Test={test_acc:.2%}")
        
        results[config['name']] = best_acc
        print(f"  Best: {best_acc:.2%}")
    
    return results


class DeepDFALayerOptimized(nn.Module):
    """优化版DFA层"""
    
    def __init__(self, layer_sizes, activation='tanh'):
        super().__init__()
        self.layers = nn.ModuleList()
        
        for i in range(len(layer_sizes) - 1):
            linear = nn.Linear(layer_sizes[i], layer_sizes[i+1])
            # He初始化
            nn.init.kaiming_normal_(linear.weight, nonlinearity='tanh')
            self.layers.append(linear)
        
        self.activation = activation
        
        # 优化：缩放的反馈权重
        self.feedback_weights = nn.ParameterList()
        for i in range(len(layer_sizes) - 1):
            fb = nn.Parameter(torch.randn(layer_sizes[i+1], layer_sizes[-1]) * 0.05)
            nn.init.orthogonal_(fb)
            self.feedback_weights.append(fb)
    
    def forward(self, x, targets=None):
        activations = [x]
        
        for i, layer in enumerate(self.layers):
            x = layer(x)
            if i < len(self.layers) - 1:
                x = torch.tanh(x)  # 使用tanh减少梯度消失
            activations.append(x)
        
        return activations[-1], activations
    
    def get_dfa_gradients(self, error, activations):
        grads = []
        
        for i in range(len(self.layers) - 1, -1, -1):
            # DFA反馈
            feedback = self.feedback_weights[i] @ error
            
            # 激活函数导数
            if i > 0:
                grad_act = 1 - activations[i] ** 2  # tanh导数
                feedback = feedback * grad_act
            
            # 权重梯度
            grad_w = activations[i].unsqueeze(1) @ feedback.unsqueeze(0)
            grads.insert(0, grad_w)
        
        return grads


class OptimizedDFATrainer:
    """优化版DFA训练器"""
    
    def __init__(self, model, lr=0.02, feedback_lr=0.005, momentum=0.9):
        self.model = model
        self.lr = lr
        self.feedback_lr = feedback_lr
        self.momentum = momentum
        
        self.feedback_optimizer = optim.Adam(model.feedback_weights, lr=feedback_lr)
    
    def train_epoch(self, train_loader):
        self.model.train()
        correct = 0
        total = 0
        
        for X, y in train_loader:
            output, activations = self.model(X)
            
            # One-hot编码
            target_onehot = torch.zeros_like(output)
            target_onehot.scatter_(1, y.unsqueeze(1), 1.0)
            error = output - target_onehot
            
            # DFA梯度
            grads = self.model.get_dfa_gradients(error, activations)
            
            # 应用梯度
            with torch.no_grad():
                for i, (layer, grad) in enumerate(zip(self.model.layers, grads)):
                    layer.weight -= self.lr * grad
                    if layer.bias is not None:
                        layer.bias -= self.lr * grad.mean(dim=0) * 0.1
            
            # 更新反馈权重
            self.feedback_optimizer.step()
            self.feedback_optimizer.zero_grad()
            
            # 统计
            pred = output.argmax(dim=1)
            correct += (pred == y).sum().item()
            total += y.size(0)
        
        return correct / total
    
    def evaluate(self, test_loader):
        self.model.eval()
        correct = 0
        total = 0
        
        with torch.no_grad():
            for X, y in test_loader:
                output, _ = self.model(X)
                pred = output.argmax(dim=1)
                correct += (pred == y).sum().item()
                total += y.size(0)
        
        return correct / total


if __name__ == "__main__":
    results = run_precision_test()
    
    print("\n" + "=" * 70)
    print("Results Summary")
    print("=" * 70)
    
    target = 0.95
    all_pass = True
    
    for name, acc in results.items():
        status = "[PASS]" if acc >= target else "[NEED IMPROVEMENT]"
        if acc < target:
            all_pass = False
        print(f"{name:15} | {acc:.2%} | {status}")
    
    print()
    if all_pass:
        print("[SUCCESS] All configs >= 95%!")
    else:
        print("[NEED WORK] Some configs below 95%")
        for name, acc in results.items():
            if acc < target:
                print(f"  - {name}: need {(target - acc)*100:.0f}% improvement")
    
    # 保存结果
    output = {
        "timestamp": datetime.now().isoformat(),
        "target": target,
        "results": results,
        "all_pass": all_pass
    }
    
    with open('F:/skill/evo_dfa_deep/stage1_results.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print("\n[Results saved to stage1_results.json]")
