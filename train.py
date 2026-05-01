from pathlib import Path

import pandas as pd

from src.multimodal_detector import MultimodalFakeNewsDetector


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "sample" / "news.csv"
LATEST_NEWS_PATH = ROOT / "data" / "latest_news.csv"
HISTORICAL_NEWS_PATH = ROOT / "data" / "historical_news.csv"
MODEL_PATH = ROOT / "models" / "multimodal_model.json"


def load_trusted_news_examples(limit: int = 600) -> pd.DataFrame:
    rows = []
    for path in [LATEST_NEWS_PATH, HISTORICAL_NEWS_PATH]:
        if not path.exists():
            continue
        data = pd.read_csv(path)
        for _, row in data.iterrows():
            title = str(row.get("title", "") or "")
            summary = str(row.get("summary", "") or "")
            text = f"{title}. {summary}".strip()
            if len(text) >= 35:
                rows.append({"text": text, "image_path": "", "label": "real"})
            if len(rows) >= limit:
                return pd.DataFrame(rows)
    return pd.DataFrame(rows)


def fake_variants(base_texts: list[str], trusted_texts: list[str], target_count: int) -> pd.DataFrame:
    templates = [
        "Unverified viral claim says {text}",
        "Anonymous post claims without evidence that {text}",
        "Shocking secret report online says {text}",
        "Misleading social media rumor claims {text}",
        "Conspiracy page falsely states that {text}",
        "Edited screenshot claims {text}",
        "Viral message urges everyone to share that {text}",
        "No official source confirms claim that {text}",
    ]
    realistic_claims = [
        "Election officials secretly changed thousands of votes overnight but no court record exists",
        "Government will close all banks tomorrow according to a forwarded private message",
        "A miracle herbal drink cures every virus and doctors are hiding the truth",
        "An old disaster photo is being shared as if it happened today in the capital city",
        "A celebrity was arrested today according to a cropped screenshot with no police statement",
        "A school exam has been cancelled nationwide although the ministry published no notice",
        "A vaccine causes immediate death according to an anonymous social media page",
        "A military takeover is happening tonight according to a viral audio recording",
        "A public leader attended a secret event shown in an edited image",
        "Free government money is available only after sharing a suspicious registration link",
        "A foreign news channel confirmed a war declaration but no publisher has the report",
        "A fake circular claims all universities are closed for the next month",
    ]
    rows = []
    index = 0
    seed_texts = base_texts + realistic_claims + trusted_texts[: min(len(trusted_texts), 200)]
    while len(rows) < target_count and seed_texts:
        text = seed_texts[index % len(seed_texts)]
        if index % 3 == 0:
            fake_text = text
        else:
            template = templates[index % len(templates)]
            fake_text = template.format(text=text)
        rows.append({"text": fake_text, "image_path": "", "label": "fake"})
        index += 1
    return pd.DataFrame(rows)


def main() -> None:
    if not DATA_PATH.exists():
        raise SystemExit("No dataset found. Run: python make_sample_data.py")

    sample_data = pd.read_csv(DATA_PATH)
    trusted_news = load_trusted_news_examples()
    real_news_count = len(trusted_news)

    sample_fake_texts = sample_data[sample_data["label"] == "fake"]["text"].fillna("").tolist()
    trusted_texts = trusted_news["text"].fillna("").tolist() if not trusted_news.empty else []
    collected_fake = fake_variants(sample_fake_texts, trusted_texts, max(real_news_count, 120))

    data = pd.concat([sample_data, trusted_news, collected_fake], ignore_index=True)
    texts = data["text"].fillna("").tolist()
    image_paths = [
        (ROOT / path).as_posix() if path else ""
        for path in data["image_path"].fillna("").tolist()
    ]
    labels = [1 if label == "fake" else 0 for label in data["label"].tolist()]

    model = MultimodalFakeNewsDetector()
    report = model.fit(texts, image_paths, labels)
    model.save(MODEL_PATH)

    print(f"Saved model to {MODEL_PATH}")
    print(f"Training records: {report['records']}")
    print(f"Trusted real news examples: {real_news_count}")
    print(f"Synthetic fake examples: {len(collected_fake)}")
    print(f"Feature count: {report['features']}")
    print(f"Training accuracy: {report['training_accuracy']:.2%}")


if __name__ == "__main__":
    main()
