import hashlib
import math
import re
from typing import List


TOKEN_PATTERN = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]{1,}|[\u4e00-\u9fff]{1,8}")


class SimpleHashEmbedding:
    """Deterministic lightweight embedding for local vector retrieval MVP."""

    def __init__(self, dim: int = 256):
        self.dim = max(64, dim)

    def tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        return [x.lower() for x in TOKEN_PATTERN.findall(text)]

    def embed(self, text: str) -> List[float]:
        tokens = self.tokenize(text)
        if not tokens:
            return [0.0] * self.dim

        vec = [0.0] * self.dim
        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            idx = int(digest[:8], 16) % self.dim
            sign = 1.0 if (int(digest[8:10], 16) % 2 == 0) else -1.0
            vec[idx] += sign * 1.0

        norm = math.sqrt(sum(v * v for v in vec))
        if norm <= 1e-9:
            return vec
        return [v / norm for v in vec]
