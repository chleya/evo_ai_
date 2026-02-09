import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(42)

X = torch.randn(500, 784)
y = torch.randint(0, 10, (500,))
train_loader = DataLoader(TensorDataset(X, y), batch_size=64)

X_test = torch.randn(200, 784)
y_test = torch.randint(0, 10, (200,))

layers = [784, 512, 10]

# 使用Xavier初始化
def init_linear(layer):
    nn.init.xavier_uniform_(layer.weight)
    nn.init.zeros_(layer.bias)

w0 = nn.Linear(layers[0], layers[1])
w1 = nn.Linear(layers[1], layers[2])
init_linear(w0)
init_linear(w1)

# 反馈权重使用正交初始化
B0 = nn.Parameter(torch.randn(layers[1], layers[-1]))
nn.init.orthogonal_(B0)
B0.data *= 0.1

B1 = nn.Parameter(torch.randn(layers[2], layers[-1]))
nn.init.orthogonal_(B1)
B1.data *= 0.1

print('=' * 60)
print('Evo-DFA 2-Layer Test (Improved)')
print('=' * 60)

lr = 0.1  # 增加学习率

for epoch in range(100):
    for Xb, yb in train_loader:
        batch = Xb.shape[0]
        
        # Forward
        a0 = Xb.clone()
        a1 = torch.tanh(w0(a0))
        a2 = w1(a1)
        
        # Error
        err = torch.zeros(batch, a2.shape[1])
        err.scatter_(1, yb.unsqueeze(1), 1.0)
        err = a2 - err
        
        # DFA Backward
        # Layer 1: grad = err.t() @ a1
        grad1 = err.t() @ a1 / batch
        with torch.no_grad():
            w1.weight -= lr * grad1
        
        # Layer 0: layer_err = err @ B0.t()
        layer_err0 = err @ B0.t()
        layer_err0 = layer_err0 * (1 - a1**2)
        grad0 = layer_err0.t() @ a0 / batch
        with torch.no_grad():
            w0.weight -= lr * grad0

# Eval
x = X_test
x = torch.tanh(w0(x))
x = w1(x)
acc = (x.argmax(1) == y_test).float().mean()

print(f'\nResult: {acc:.2%}')
