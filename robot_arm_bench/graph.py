"""Graph encoding of arm designs, for graph surrogates (GNNs) and for the
check "do variable link counts encode cleanly as a graph?".

A design with n links becomes a chain graph with n + 1 nodes:
  node 0      : base   features [1, 0, base_x, 0, 0, 0]
  node i >= 1 : link i features [0, 1, 0, length, width, i / max_links]
Edges are undirected parent-child pairs (stored both ways, PyG-style).

The output of `to_graph` drops straight into torch_geometric.data.Data:
    Data(x=torch.tensor(g["x"]), edge_index=torch.tensor(g["edge_index"]))
"""
from __future__ import annotations

import numpy as np

N_NODE_FEAT = 6


def to_graph(problem, x) -> dict:
    d = problem.decode(x)
    n = d["n_links"]
    feats = np.zeros((n + 1, N_NODE_FEAT))
    feats[0, 0] = 1.0
    feats[0, 2] = d["base_x"]
    for i in range(n):
        feats[i + 1] = [0.0, 1.0, 0.0, d["lengths"][i], d["widths"][i], (i + 1) / problem.max_links]
    src = np.arange(n)
    dst = np.arange(1, n + 1)
    edge_index = np.concatenate([np.stack([src, dst]), np.stack([dst, src])], 1)
    return {"x": feats, "edge_index": edge_index.astype(np.int64), "n_links": n}


def from_graph(problem, g) -> np.ndarray:
    """Inverse of to_graph (needed by graph-based generators)."""
    feats = g["x"]
    n = feats.shape[0] - 1
    lengths, widths, base = feats[1:, 3], feats[1:, 4], feats[0, 2]
    if not problem.variable_links:
        return np.array([*lengths, widths.mean(), base])
    L = problem.max_links
    x = problem.xl.copy()
    x[0] = n
    x[1:1 + n] = lengths
    x[1 + L:1 + L + n] = widths
    x[-1] = base
    return x


def padded_features(problem, X) -> np.ndarray:
    """Fixed-length vector a non-graph surrogate can use: canonical design
    vector (inactive links zeroed) plus a one-hot of the link count."""
    X = np.atleast_2d(X)
    if not problem.variable_links:
        return X.copy()
    out = []
    for x in X:
        c = problem.canonical(x)
        n = int(c[0])
        onehot = np.zeros(problem.max_links - 1)
        onehot[n - 2] = 1.0
        mask = np.zeros(2 * problem.max_links)
        mask[:n] = 1
        mask[problem.max_links:problem.max_links + n] = 1
        body = c[1:-1] * mask
        out.append(np.concatenate([onehot, body, [c[-1]]]))
    return np.array(out)
