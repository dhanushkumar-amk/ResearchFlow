import hashlib
import math
import os
import re
from collections import Counter

import httpx

STOP_WORDS = frozenset("a an and are as at be by can do does for from how in is it of on or the to was were what when where which who why with would".split())


def tokens(text):
    return [word for word in re.findall(r"[^\W_]+", text.casefold()) if word not in STOP_WORDS]


class ModelError(RuntimeError):
    pass


class Embeddings:
    def __init__(self):
        self.key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
        self.identity = f"gemini:{self.model}" if self.key else "local:hashed-tokens-v1"

    def encode(self, texts, query=False):
        if not self.key:
            vectors = []
            for text in texts:
                vector = [0.0] * 512
                for word, count in Counter(tokens(text)).items():
                    digest = hashlib.blake2b(word.encode(), digest_size=8).digest()
                    value = int.from_bytes(digest, "little")
                    vector[value % len(vector)] += (1 if value & (1 << 63) else -1) * (1 + math.log(count))
                vectors.append(vector)
            return vectors

        model = f"models/{self.model}"
        vectors = []
        try:
            with httpx.Client(timeout=30) as client:
                for start in range(0, len(texts), 50):
                    response = client.post(
                        f"https://generativelanguage.googleapis.com/v1beta/{model}:batchEmbedContents",
                        headers={"x-goog-api-key": self.key},
                        json={"requests": [
                            {"model": model, "content": {"parts": [{"text": text}]},
                             "taskType": "RETRIEVAL_QUERY" if query else "RETRIEVAL_DOCUMENT"}
                            for text in texts[start:start + 50]
                        ]},
                    )
                    response.raise_for_status()
                    vectors.extend(item["values"] for item in response.json()["embeddings"])
        except (httpx.HTTPError, ValueError, TypeError, KeyError):
            raise ModelError("Gemini embeddings are temporarily unavailable.") from None
        if len(vectors) != len(texts) or any(not vector for vector in vectors):
            raise ModelError("Gemini returned incomplete embeddings.")
        return vectors
