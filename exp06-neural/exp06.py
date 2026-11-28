"""Experiment 6: two-layer network on XOR, NumPy only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import plt, save, dump

E = "exp06-neural"
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
y = np.array([[0], [1], [1], [0]], dtype=float)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def train_xor(lr, epochs=20000, seed=1, hidden=4, zero_init=False):
    rng = np.random.default_rng(seed)
    W1 = np.zeros((2, hidden)) if zero_init else rng.normal(0, 1, (2, hidden)); b1 = np.zeros((1, hidden))
    W2 = np.zeros((hidden, 1)) if zero_init else rng.normal(0, 1, (hidden, 1)); b2 = np.zeros((1, 1))
    loss = []
    for _ in range(epochs):
        h = sigmoid(X @ W1 + b1); o = sigmoid(h @ W2 + b2)
        loss.append(float(np.mean((o - y) ** 2)))
        do = (o - y) * o * (1 - o)
        dW2 = h.T @ do; db2 = do.sum(0, keepdims=True)
        dh = (do @ W2.T) * h * (1 - h)
        dW1 = X.T @ dh; db1 = dh.sum(0, keepdims=True)
        W2 -= lr * dW2; b2 -= lr * db2; W1 -= lr * dW1; b1 -= lr * db1
    return (W1, b1, W2, b2), np.array(loss)


def predict(p, Z):
    W1, b1, W2, b2 = p
    return sigmoid(sigmoid(Z @ W1 + b1) @ W2 + b2)


rng = np.random.default_rng(1)
W1 = rng.normal(0, 1, (2, 4)); W2 = rng.normal(0, 1, (4, 1))
init_loss = float(np.mean((sigmoid(sigmoid(X @ W1) @ W2) - y) ** 2))

R = {"init_loss": init_loss, "rows": []}
fig, ax = plt.subplots(figsize=(8, 3))
params = {}
for lr in (0.05, 0.5, 2.0, 10.0):
    p, l = train_xor(lr)
    params[lr] = p
    pr = predict(p, X).ravel()
    correct = bool(np.all((pr > 0.5) == y.ravel().astype(bool)))
    e01 = int(np.argmax(l < 0.01)) if np.any(l < 0.01) else None
    R["rows"].append(dict(lr=lr, final=l[-1], preds=pr.round(3).tolist(), correct=correct, epoch_mse_below_0p01=e01))
    ax.semilogy(l, lw=1.0, label=f"learning rate = {lr}")
ax.set_xlabel("epoch"); ax.set_ylabel("mean squared error\n(log scale, dimensionless)"); ax.legend(fontsize=8)
save(fig, E, "fig6_1_loss_curves.png")

pz, lz = train_xor(2.0, zero_init=True)
W1z = pz[0]
R["zero_init"] = dict(final=lz[-1], preds=predict(pz, X).ravel().round(3).tolist(),
                      hidden_cols_identical=bool(np.allclose(W1z, W1z[:, :1])))

p = params[2.0]
gx, gy = np.meshgrid(np.linspace(-0.25, 1.25, 300), np.linspace(-0.25, 1.25, 300))
Z = predict(p, np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
fig, ax = plt.subplots(figsize=(4.6, 4))
cf = ax.contourf(gx, gy, Z, levels=np.linspace(0, 1, 11), cmap="Greys")
ax.contour(gx, gy, Z, levels=[0.5], colors="#c0392b", linewidths=1.5)
for (a, b), t in zip(X, y.ravel()):
    ax.plot(a, b, "s" if t else "o", ms=10, mfc="white" if t else "#1f3b73", mec="k")
cb = fig.colorbar(cf, ax=ax); cb.set_label("network output o (probability of class 1)")
ax.set_xlabel("input x$_1$ (dimensionless)"); ax.set_ylabel("input x$_2$ (dimensionless)"); ax.grid(False)
save(fig, E, "fig6_2_decision_boundary.png")
dump(E, R)
print(R)
