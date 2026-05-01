import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat


TOKEN_PATTERN = re.compile(r"[a-zA-Z][a-zA-Z']+")


def sigmoid(value: float) -> float:
    if value >= 0:
        z = math.exp(-value)
        return 1 / (1 + z)
    z = math.exp(value)
    return z / (1 + z)


class MultimodalFakeNewsDetector:
    def __init__(self, max_vocab_size: int = 2200, learning_rate: float = 0.12, epochs: int = 1200):
        self.max_vocab_size = max_vocab_size
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.vocab = []
        self.idf = {}
        self.weights = None
        self.bias = 0.0
        self.feature_mean = None
        self.feature_std = None
        self.image_feature_names = [
            "image_brightness",
            "image_contrast",
            "image_red_level",
            "image_green_level",
            "image_blue_level",
            "image_red_dominance",
            "image_saturation_proxy",
        ]
        self.stopwords = {
            "about", "after", "again", "against", "also", "and", "are", "because", "been", "before",
            "being", "between", "but", "can", "could", "from", "has", "have", "into", "its", "more",
            "new", "news", "not", "over", "said", "says", "than", "that", "the", "their", "then",
            "there", "they", "this", "through", "under", "was", "were", "with", "would", "you",
        }

    def tokenize(self, text: str) -> list[str]:
        return [token.lower() for token in TOKEN_PATTERN.findall(text or "")]

    def text_terms(self, text: str) -> list[str]:
        tokens = [token for token in self.tokenize(text) if len(token) > 2 and token not in self.stopwords]
        bigrams = [f"{left}_{right}" for left, right in zip(tokens, tokens[1:])]
        return tokens + bigrams

    def fit(self, texts: list[str], image_paths: list[str], labels: list[int]) -> dict:
        self._build_vocab(texts)
        x = self._build_matrix(texts, image_paths)
        y = np.array(labels, dtype=float)

        self.feature_mean = x.mean(axis=0)
        self.feature_std = x.std(axis=0)
        self.feature_std[self.feature_std == 0] = 1.0
        x = (x - self.feature_mean) / self.feature_std

        self.weights = np.zeros(x.shape[1], dtype=float)
        self.bias = 0.0

        for _ in range(self.epochs):
            logits = x @ self.weights + self.bias
            predictions = 1 / (1 + np.exp(-np.clip(logits, -30, 30)))
            error = predictions - y
            self.weights -= self.learning_rate * (x.T @ error / len(y))
            self.bias -= self.learning_rate * float(error.mean())

        probabilities = self.predict_batch(texts, image_paths)
        accuracy = float(np.mean([(p >= 0.5) == bool(label) for p, label in zip(probabilities, labels)]))
        return {"training_accuracy": accuracy, "records": len(labels), "features": x.shape[1]}

    def predict_batch(self, texts: list[str], image_paths: list[str]) -> list[float]:
        x = self._build_matrix(texts, image_paths)
        x = self._scale(x)
        logits = x @ self.weights + self.bias
        return [sigmoid(float(value)) for value in logits]

    def predict(self, text: str, image_path: str | None = None) -> dict:
        probability_fake = self.predict_batch([text], [image_path or ""])[0]
        label = "fake" if probability_fake >= 0.5 else "real"
        return {
            "label": label,
            "probability_fake": probability_fake,
            "probability_real": 1 - probability_fake,
            "explanation": self.explain(text, image_path),
        }

    def explain(self, text: str, image_path: str | None = None, limit: int = 8) -> dict:
        raw = self._build_matrix([text], [image_path or ""])[0]
        scaled = self._scale(raw.reshape(1, -1))[0]
        contributions = scaled * self.weights
        names = [f"text:{term.replace('_', ' ')}" for term in self.vocab] + self.image_feature_names

        ranked = sorted(zip(names, contributions), key=lambda item: abs(item[1]), reverse=True)
        positive = [{"feature": name, "impact": float(value)} for name, value in ranked if value > 0][:limit]
        negative = [{"feature": name, "impact": float(value)} for name, value in ranked if value < 0][:limit]
        return {
            "fake_evidence": positive,
            "real_evidence": negative,
        }

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "max_vocab_size": self.max_vocab_size,
            "learning_rate": self.learning_rate,
            "epochs": self.epochs,
            "vocab": self.vocab,
            "idf": self.idf,
            "weights": self.weights.tolist(),
            "bias": self.bias,
            "feature_mean": self.feature_mean.tolist(),
            "feature_std": self.feature_std.tolist(),
            "stopwords": sorted(self.stopwords),
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "MultimodalFakeNewsDetector":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        model = cls(payload["max_vocab_size"], payload["learning_rate"], payload["epochs"])
        model.vocab = payload["vocab"]
        model.idf = payload["idf"]
        model.weights = np.array(payload["weights"], dtype=float)
        model.bias = float(payload["bias"])
        model.feature_mean = np.array(payload["feature_mean"], dtype=float)
        model.feature_std = np.array(payload["feature_std"], dtype=float)
        model.stopwords = set(payload.get("stopwords", model.stopwords))
        return model

    def _build_vocab(self, texts: list[str]) -> None:
        document_frequency = Counter()
        token_frequency = Counter()
        for text in texts:
            tokens = self.text_terms(text)
            token_frequency.update(tokens)
            document_frequency.update(set(tokens))

        self.vocab = [
            word
            for word, count in token_frequency.most_common(self.max_vocab_size)
            if count >= 2 or "_" in word
        ][: self.max_vocab_size]
        document_count = len(texts)
        self.idf = {
            word: math.log((1 + document_count) / (1 + document_frequency[word])) + 1
            for word in self.vocab
        }

    def _text_features(self, text: str) -> list[float]:
        counts = Counter(self.text_terms(text))
        total = sum(counts.values()) or 1
        return [(counts[word] / total) * self.idf.get(word, 1.0) for word in self.vocab]

    def _image_features(self, image_path: str | None) -> list[float]:
        if not image_path or not Path(image_path).exists():
            if self.feature_mean is not None:
                return self.feature_mean[-len(self.image_feature_names):].tolist()
            return [0.0] * len(self.image_feature_names)

        image = Image.open(image_path).convert("RGB").resize((128, 128))
        stat = ImageStat.Stat(image)
        mean_r, mean_g, mean_b = [value / 255 for value in stat.mean]
        std_r, std_g, std_b = [value / 255 for value in stat.stddev]
        brightness = (mean_r + mean_g + mean_b) / 3
        contrast = (std_r + std_g + std_b) / 3
        red_dominance = mean_r - ((mean_g + mean_b) / 2)
        saturation_proxy = max(mean_r, mean_g, mean_b) - min(mean_r, mean_g, mean_b)
        return [brightness, contrast, mean_r, mean_g, mean_b, red_dominance, saturation_proxy]

    def _build_matrix(self, texts: list[str], image_paths: list[str]) -> np.ndarray:
        rows = []
        for text, image_path in zip(texts, image_paths):
            rows.append(self._text_features(text) + self._image_features(image_path))
        return np.array(rows, dtype=float)

    def _scale(self, x: np.ndarray) -> np.ndarray:
        return (x - self.feature_mean) / self.feature_std
