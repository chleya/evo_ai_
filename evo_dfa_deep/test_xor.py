import torch
import torch.nn as nn

torch.manual_seed(42)

# 简单任务：xor
X = torch.tensor([[0,0], [0,1], [1,0], [1,1]], dtype=torch.float32)
y = torch.tensor([[0], [1], [1], [0]], dtype=torch.float32)

print('=' * 60)
print('XOR Task with DFA')
print('=' * 60)

# 2-4-1 network
w0 = nn.Linear(2, 4)
w1 = nn.Linear(4, 1)
nn.init.xavier_uniform_(w0.weight)
nn.init.xavier_uniform_(w1.weight)

B0 = nn.Parameter(torch.randn(4, 1) * 0.1)
B1 = nn.Parameter(torch.randn(1, 1) * 0.1)

print(f'Network: 2 -> 4 -> 1')
print(f'w0.weight: {w0.weight.shape}')
print(f'w1.weight: {w1.weight.shape}')

for epoch in range(1000):
    # Forward
    a0 = X
    a1 = torch.tanh(w0(a0))
    a2 = torch.sigmoid(w1(a1))
    
    # Loss
    loss = nn.functional.mse_loss(a2, y)
    
    # Error at output
    err = a2 - y  # (4, 1)
    
    # DFA Backward
    # Layer 1: grad = err.t() @ a1
    grad1 = err.t() @ a1 / 4
    with torch.no_grad():
        w1.weight -= 0.5 * grad1
    
    # Layer 0: e_0 = B0 @ err
    layer_err0 = err @ B0.t() * (1 - a1**2)
    grad0 = layer_err0.t() @ a0 / 4
    with torch.no_grad():
        w0.weight -= 0.5 * grad0
    
    if (epoch + 1) % 200 == 0:
        pred = (a2 > 0.5).float()
        acc = (pred == y).float().mean()
        print(f'Epoch {epoch+1}: Loss={loss.item():.4f}, Acc={acc.item()*100:.0f}%')

# Final
a1 = torch.tanh(w0(X))
a2 = torch.sigmoid(w1(a1))
pred = (a2 > 0.5).float()
acc = (pred == y).float().mean()
print(f'\nFinal: {acc.item()*100:.0f}% correct')
print(f'Predictions: {a2.squeeze().tolist()}')
