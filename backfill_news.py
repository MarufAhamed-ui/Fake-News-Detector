import json
import os
import urllib.error
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import news_agent
from src.multimodal_detector import MultimodalFakeNewsDetector


ROOT = Path(__file__).resolve().parent
BACKFILL_STATE_PATH = ROOT / "data" / "backfill_state.json"
BACKFILL_OUTPUT_PATH = ROOT / "data" / "historical_news.csv"

DEFAULT_END_DATE = date.today()
DEFAULT_START_DATE = DEFAULT_END_DATE - timedelta(days=183)

MAX_ITEMS = int(os.getenv("BACKFILL_MAX_ITEMS", "500"))
MAX_SOURCES = int(os.getenv("BACKFILL_MAX_SOURCES", "80"))
WINDOW_DAYS = int(os.getenv("BACKFILL_WINDOW_DAYS", "14"))


def parse_yyyy_mm_dd(value: str, fallback: date) -> date:
    if not value:
        return fallback
    return datetime.strptime(value, "%Y-%m-%d").date()


def date_windows(start: date, end: date) -> list[tuple[date, date]]:
    windows = []
    current = start
    while current < end:
        next_date = min(current + timedelta(days=WINDOW_DAYS), end)
        windows.append((current, next_date))
        current = next_date
    return windows


def publisher_sources() -> list[dict]:
    publisher_groups = json.loads(news_agent.PUBLISHERS_PATH.read_text(encoding="utf-8"))
    sources = []
    for group_name, publishers in publisher_groups.items():
        for publisher in publishers:
            sources.append({
                "group": group_name,
                "name": f"{publisher['name']} ({group_name})",
                "domain": publisher["domain"],
            })
    return sources


def google_news_historical_url(domain: str, start: date, end: date) -> str:
    query = urllib.parse.quote(f"site:{domain} after:{start.isoformat()} before:{end.isoformat()}")
    return f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def load_state() -> dict:
    if not BACKFILL_STATE_PATH.exists():
        return {"source_index": 0, "window_index": 0}
    return json.loads(BACKFILL_STATE_PATH.read_text(encoding="utf-8"))


def save_state(source_index: int, window_index: int) -> None:
    BACKFILL_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    BACKFILL_STATE_PATH.write_text(
        json.dumps({"source_index": source_index, "window_index": window_index}, indent=2),
        encoding="utf-8",
    )


def append_historical_csv(items: list[news_agent.NewsItem]) -> None:
    previous_path = news_agent.OUTPUT_PATH
    news_agent.OUTPUT_PATH = BACKFILL_OUTPUT_PATH
    try:
        news_agent.append_local_csv(items)
    finally:
        news_agent.OUTPUT_PATH = previous_path


def collect_backfill() -> list[news_agent.NewsItem]:
    if not news_agent.MODEL_PATH.exists():
        raise SystemExit("Model not found. Run python make_sample_data.py and python train.py first.")

    start_date = parse_yyyy_mm_dd(os.getenv("BACKFILL_START_DATE", ""), DEFAULT_START_DATE)
    end_date = parse_yyyy_mm_dd(os.getenv("BACKFILL_END_DATE", ""), DEFAULT_END_DATE)
    windows = date_windows(start_date, end_date)
    sources = publisher_sources()
    state = load_state()
    source_index = int(state.get("source_index", 0))
    window_index = int(state.get("window_index", 0))

    model = MultimodalFakeNewsDetector.load(news_agent.MODEL_PATH)
    seen_urls = news_agent.load_seen_urls()
    fetched_at = datetime.now(timezone.utc).isoformat()
    collected = []
    checked_sources = 0

    while checked_sources < MAX_SOURCES and len(collected) < MAX_ITEMS:
        if source_index >= len(sources):
            source_index = 0
            window_index += 1
        if window_index >= len(windows):
            save_state(source_index, window_index)
            print("Backfill complete for configured date range.")
            return collected

        source = sources[source_index]
        start, end = windows[window_index]
        rss_source = {
            "name": source["name"],
            "url": google_news_historical_url(source["domain"], start, end),
        }

        try:
            raw_items = news_agent.fetch_source(rss_source)
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as error:
            print(f"Skipped {source['name']} {start} to {end}: {error}")
            raw_items = []

        for raw in raw_items:
            if raw["url"] in seen_urls:
                continue
            text = f"{raw['title']} {raw['summary']}".strip()
            prediction = model.predict(text)
            collected.append(news_agent.NewsItem(
                fetched_at=fetched_at,
                published_at=raw["published_at"],
                source=raw["source"],
                title=raw["title"],
                summary=raw["summary"],
                url=raw["url"],
                predicted_label=prediction["label"],
                fake_probability=prediction["probability_fake"],
            ))
            seen_urls.add(raw["url"])
            if len(collected) >= MAX_ITEMS:
                break

        checked_sources += 1
        source_index += 1

    news_agent.save_seen_urls(seen_urls)
    save_state(source_index, window_index)
    return collected


def main() -> None:
    items = collect_backfill()
    if not items:
        print("No historical news items found in this batch.")
        return

    append_historical_csv(items)
    news_agent.post_to_google_sheet(items)
    print(f"Backfilled {len(items)} historical news items.")
    print(f"Historical backup: {BACKFILL_OUTPUT_PATH}")


if __name__ == "__main__":
    main()

