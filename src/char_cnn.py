"""Character-level CNN for URLs (small version of URLNet, Le et al., 2018).

The model reads the URL text letter by letter. Each character becomes a vector
(embedding), several convolution filters of different widths look for short
patterns (like "-login" or "secure"), a max-pool keeps the strongest match of each
filter, and a small dense layer gives the probability of phishing.

The alphabet is fixed by hand (nothing is learned from the data), so there is no leakage.
"""
import string

import numpy as np
import torch
import torch.nn as nn

ALPHABET = string.ascii_lowercase + string.digits + "-._~:/?#[]@!$&'()*+,;=%"
CHAR_TO_ID = {c: i + 2 for i, c in enumerate(ALPHABET)}   # 0 = padding, 1 = unknown character


def encode(texts, max_len):
    """Turn strings into a (n, max_len) array of character ids. Long strings are cut."""
    out = np.zeros((len(texts), max_len), dtype=np.int64)
    for row, text in enumerate(texts):
        ids = [CHAR_TO_ID.get(c, 1) for c in str(text).lower()[:max_len]]
        out[row, :len(ids)] = ids
    return torch.from_numpy(out)


class CharCNN(nn.Module):
    def __init__(self, emb_dim=32, kernel_sizes=(3, 4, 5, 6), n_filters=64, dropout=0.5):
        super().__init__()
        self.embedding = nn.Embedding(len(ALPHABET) + 2, emb_dim, padding_idx=0)
        self.convs = nn.ModuleList([nn.Conv1d(emb_dim, n_filters, k) for k in kernel_sizes])
        self.head = nn.Sequential(nn.Dropout(dropout),
                                  nn.Linear(n_filters * len(kernel_sizes), 64), nn.ReLU(),
                                  nn.Dropout(dropout), nn.Linear(64, 1))

    def forward(self, ids):
        x = self.embedding(ids).transpose(1, 2)                      # (batch, emb, length)
        pooled = [torch.relu(conv(x)).max(dim=2).values for conv in self.convs]
        return self.head(torch.cat(pooled, dim=1)).squeeze(1)       # one score (logit) per URL


def predict_proba(model, ids, batch_size=2048):
    model.eval()
    with torch.no_grad():
        return np.concatenate([torch.sigmoid(model(ids[i:i + batch_size])).numpy()
                               for i in range(0, len(ids), batch_size)])
