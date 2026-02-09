import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(42)

# 数据
X = torch.randn(500, 784)
y = torch.randint(0, 10, (500,))
train_loader = DataLoader(TensorDataset(X, y), batch_size=64)

X_test = torch.randn(200, 784)
y_test = torch.randint(0, 10, (200,))

class SimpleDFA:
    def __init__(self, layer_sizes, lr=0.1):
        self.lr = lr
        self.layers = []
        self.B = []
        
        for i in range(len(layer_sizes)-1):
            w = torch.randn(layer_sizes[i], layer_sizes[i+1]) * 0.1 / (layer_sizes[i] ** 0.5)
            self.layers.append(nn.Parameter(w))
            B = torch.randn(layer_sizes[i+1], layer_sizes[-1]) * 0.05
            self.B.append(nn.Parameter(B))
    
    def forward(self, x):
        for i, w in enumerate(self.layers):
            x = x @ w.t()
            if i < len(self.layers)-1:
                x = torch.tanh(x)
        return x
    
    def train_step(self, x, y):
        batch = x.shape[0]
        
        # Forward with saved pre-activations
        pre_acts = [x]
        for i, w in enumerate(self.layers[:-1]):
            x = x @ w.t()
            x = torch.tanh(x)
            pre_acts.append(x)
        x = x @ self.layers[-1].t()
        pre_acts.append(x)
        
        # Error
        err = torch.zeros(batch, x.shape[1])
        err.scatter_(1, y.unsqueeze(1), 1.0)
        err = x - err
        
        # DFA Backward
        for i in range(len(self.layers)-1, -1, -1):
            if i == len(self.layers)-1:
                layer_err = err
            else:
                layer_err = err @ self.B[i].t()
            
            if i > 0:
                layer_err = layer_err * (1 - pre_acts[i]**2)
            
            # grad = pre_acts[i].t() @ layer_err
            grad = pre_acts[i].t() @ layer_err / batch
            
            with torch.no_grad():
                self.layers[i] -= self.lr * grad
        
        return (pre_acts[-1].argmax(1) == y).float().mean()

def test_layers(name, layers, epochs=100):
    print(f'\n[{name}]')
    model = SimpleDFA(layers, lr=0.1)
    best = 0
    
    for e in range(epochs):
        for Xb, yb in train_loader:
            model.train_step(Xb, yb)
        
        with torch.no_grad():
            out = model.forward(X_test)
            acc = (out.argmax(1) == y_test).float().mean()
            if acc > best:
                best = acc
    
    print(f'  Best: {best:.2%}')
    return best

print('=' * 60)
print('Evo-DFA Precision Test')
print('=' * 60)

test_layers('2-layer', [784, 512, 10])
test_layers('4-layer', [784, 512, 256, 10])
test_layers('8-layer', [784, 512, 256, 128, 64, 32, 16, 10])
