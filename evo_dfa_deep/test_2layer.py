import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(42)

X = torch.randn(300, 784)
y = torch.randint(0, 10, (300,))
train_loader = DataLoader(TensorDataset(X, y), batch_size=64)

X_test = torch.randn(100, 784)
y_test = torch.randint(0, 10, (100,))

layers = [784, 512, 10]

# 手动初始化权重
w0 = nn.Linear(layers[0], layers[1])
w1 = nn.Linear(layers[1], layers[2])
B0 = nn.Parameter(torch.randn(layers[1], layers[-1]) * 0.1)
B1 = nn.Parameter(torch.randn(layers[2], layers[-1]) * 0.1)

print('=' * 60)
print('Evo-DFA 2-Layer Test')
print('=' * 60)

for epoch in range(50):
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
        
        # Backward - DFA
        # Layer 1 (output)
        grad1 = a1.t() @ err / batch
        with torch.no_grad():
            w1.weight -= 0.02 * grad1
        
        # Layer 0 (hidden)
        layer_err0 = err @ B0.t() * (1 - a1**2)
        grad0 = a0.t() @ layer_err0 / batch
        with torch.no_grad():
            w0.weight -= 0.02 * grad0

# Eval
x = X_test
x = torch.tanh(w0(x))
x = w1(x)
acc = (x.argmax(1) == y_test).float().mean()

print(f'\nResult: {acc:.2%}')
