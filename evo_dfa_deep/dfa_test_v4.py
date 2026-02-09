import torch
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(42)

# 数据
X = torch.randn(500, 784)
y = torch.randint(0, 10, (500,))
train_loader = DataLoader(TensorDataset(X, y), batch_size=64)

X_test = torch.randn(200, 784)
y_test = torch.randint(0, 10, (200,))

def create_dfa(layer_sizes, lr=0.1):
    # 权重: (in, out)
    w = [torch.randn(layer_sizes[i], layer_sizes[i+1]) * 0.05 for i in range(len(layer_sizes)-1)]
    # 反馈: (out, output_dim)
    B = [torch.randn(layer_sizes[i+1], layer_sizes[-1]) * 0.02 for i in range(len(layer_sizes)-1)]
    return w, B

def forward(x, w):
    for i in range(len(w)-1):
        x = x @ w[i]
        x = torch.tanh(x)
    x = x @ w[-1]
    return x

def train_step(x, y, w, B, lr=0.1):
    batch = x.shape[0]
    
    # Forward - 使用不同变量名避免引用问题
    a0 = x
    a1 = torch.tanh(a0 @ w[0])
    a2 = a1 @ w[1]
    
    # Error
    err = torch.zeros(batch, a2.shape[1])
    err.scatter_(1, y.unsqueeze(1), 1.0)
    err = a2 - err
    
    # Backward
    # Layer 1
    grad1 = a1.t() @ err / batch
    w[1] -= lr * grad1
    
    # Layer 0
    layer_err0 = err @ B[0].t() * (1 - a1**2)
    grad0 = a0.t() @ layer_err0 / batch
    w[0] -= lr * grad0
    
    return (a2.argmax(1) == y).float().mean()

def test(name, layers, epochs=100):
    print(f'\n[{name}]')
    w, B = create_dfa(layers, lr=0.1)
    best = 0
    
    for e in range(epochs):
        for Xb, yb in train_loader:
            train_step(Xb, yb, w, B, lr=0.1)
        
        with torch.no_grad():
            out = forward(X_test, w)
            acc = (out.argmax(1) == y_test).float().mean()
            best = max(best, acc)
    
    print(f'  Best: {best:.2%}')
    return best

print('=' * 60)
print('Evo-DFA Precision Test')
print('=' * 60)

test('2-layer', [784, 512, 10])
test('4-layer', [784, 512, 256, 10])
