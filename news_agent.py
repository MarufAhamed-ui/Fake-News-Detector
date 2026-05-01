import csv
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path

from src.multimodal_detector import MultimodalFakeNewsDetector


ROOT = Path(__file__).resolve().parent
SOURCES_PATH = ROOT / "config" / "news_sources.json"
PUBLISHERS_PATH = ROOT / "config" / "news_publishers.json"
SETTINGS_PATH = ROOT / "config" / "news_agent_settings.json"
MODEL_PATH = ROOT / "models" / "multimodal_model.json"
OUTPUT_PATH = ROOT / "data" / "latest_news.csv"
SEEN_PATH = ROOT / "data" / "seen_news_urls.json"
MAX_ITEMS_PER_RUN = int(os.getenv("NEWS_AGENT_MAX_ITEMS", "0"))
MAX_SOURCES_PER_RUN = int(os.getenv("NEWS_AGENT_MAX_SOURCES", "0"))
SHEET_BATCH_SIZE = int(os.getenv("NEWS_AGENT_SHEET_BATCH_SIZE", "50"))
RECENT_HOURS = int(os.getenv("NEWS_AGENT_RECENT_HOURS", "168"))
PENDING_SHEET_PATH = ROOT / "data" / "pending_sheet_rows.json"


@dataclass
class NewsItem:
    fetched_at: str
    published_at: str
    source: str
    title: str
    summary: str
    url: str
    predicted_label: str
    fake_probability: float

    def as_dict(self) -> dict:
        return {
            "fetched_at": self.fetched_at,
            "published_at": self.published_at,
            "source": self.source,
            "title": self.title,
            "summary": self.summary,
            "url": self.url,
            "predicted_label": self.predicted_label,
            "fake_probability": round(self.fake_probability, 4),
        }

    @classmethod
    def from_dict(cls, row: dict) -> "NewsItem":
        return cls(
            fetched_at=row.get("fetched_at", ""),
            published_at=row.get("published_at", ""),
            source=row.get("source", ""),
            title=row.get("title", ""),
            summary=row.get("summary", ""),
            url=row.get("url", ""),
            predicted_label=row.get("predicted_label", ""),
            fake_probability=float(row.get("fake_probability") or 0),
        )


def clean_html(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def parse_date(value: str) -> str:
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
    except Exception:
        return clean_html(value)


def is_recent_news(published_at: str) -> bool:
    if RECENT_HOURS <= 0 or not published_at:
        return True
    try:
        published = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
    except ValueError:
        return True
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    return published >= datetime.now(timezone.utc) - timedelta(hours=RECENT_HOURS)


def text_of(parent: ET.Element, tag: str) -> str:
    child = parent.find(tag)
    return "" if child is None or child.text is None else child.text


def fetch_source(source: dict) -> list[dict]:
    request = urllib.request.Request(
        source["url"],
        headers={"User-Agent": "ThesisFakeNewsAgent/1.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        xml_text = response.read().decode("utf-8", errors="replace")

    root = ET.fromstring(xml_text)
    channel_items = root.findall("./channel/item")
    atom_items = root.findall("{http://www.w3.org/2005/Atom}entry")

    items = []
    for item in channel_items:
        title = clean_html(text_of(item, "title"))
        summary = clean_html(text_of(item, "description"))
        url = clean_html(text_of(item, "link"))
        published_at = parse_date(text_of(item, "pubDate"))
        if title and url:
            items.append({
                "source": source["name"],
                "title": title,
                "summary": summary,
                "url": url,
                "published_at": published_at,
            })

    for item in atom_items:
        ns = "{http://www.w3.org/2005/Atom}"
        title = clean_html(text_of(item, f"{ns}title"))
        summary = clean_html(text_of(item, f"{ns}summary"))
        link = item.find(f"{ns}link")
        url = link.attrib.get("href", "") if link is not None else ""
        published_at = parse_date(text_of(item, f"{ns}published") or text_of(item, f"{ns}updated"))
        if title and url:
            items.append({
                "source": source["name"],
                "title": title,
                "summary": summary,
                "url": url,
                "published_at": published_at,
            })

    return items


def google_news_url_for_domain(domain: str) -> str:
    query = urllib.parse.quote(f"site:{domain}")
    return f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def load_sources() -> list[dict]:
    sources = []
    if SOURCES_PATH.exists():
        sources.extend(json.loads(SOURCES_PATH.read_text(encoding="utf-8")))

    if PUBLISHERS_PATH.exists():
        publisher_groups = json.loads(PUBLISHERS_PATH.read_text(encoding="utf-8"))
        for group_name, publishers in publisher_groups.items():
            for publisher in publishers:
                sources.append({
                    "name": f"{publisher['name']} ({group_name})",
                    "url": google_news_url_for_domain(publisher["domain"]),
                })

    unique = {}
    for source in sources:
        unique[source["url"]] = source
    return list(unique.values())


def rotate_sources(sources: list[dict]) -> list[dict]:
    if MAX_SOURCES_PER_RUN <= 0 or len(sources) <= MAX_SOURCES_PER_RUN:
        return sources

    state_path = ROOT / "data" / "news_source_cursor.json"
    cursor = 0
    if state_path.exists():
        cursor = int(json.loads(state_path.read_text(encoding="utf-8")).get("cursor", 0))

    selected = [sources[(cursor + offset) % len(sources)] for offset in range(MAX_SOURCES_PER_RUN)]
    next_cursor = (cursor + MAX_SOURCES_PER_RUN) % len(sources)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps({"cursor": next_cursor}, indent=2), encoding="utf-8")
    return selected


def load_seen_urls() -> set[str]:
    if not SEEN_PATH.exists():
        return set()
    return set(json.loads(SEEN_PATH.read_text(encoding="utf-8")))


def save_seen_urls(urls: set[str]) -> None:
    SEEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    SEEN_PATH.write_text(json.dumps(sorted(urls), indent=2), encoding="utf-8")


def append_local_csv(items: list[NewsItem]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    file_exists = OUTPUT_PATH.exists()
    with OUTPUT_PATH.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(NewsItem("", "", "", "", "", "", "", 0).as_dict().keys()))
        if not file_exists:
            writer.writeheader()
        for item in items:
            writer.writerow(item.as_dict())


def load_pending_sheet_rows() -> list[NewsItem]:
    if not PENDING_SHEET_PATH.exists():
        return []
    rows = json.loads(PENDING_SHEET_PATH.read_text(encoding="utf-8"))
    return [NewsItem.from_dict(row) for row in rows]


def save_pending_sheet_rows(items: list[NewsItem]) -> None:
    PENDING_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    if items:
        PENDING_SHEET_PATH.write_text(
            json.dumps([item.as_dict() for item in items], indent=2),
            encoding="utf-8",
        )
    elif PENDING_SHEET_PATH.exists():
        PENDING_SHEET_PATH.unlink()


def post_to_google_sheet(items: list[NewsItem]) -> None:
    settings = {}
    if SETTINGS_PATH.exists():
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))

    webhook_url = os.getenv("SHEET_WEBHOOK_URL", "").strip() or settings.get("sheet_webhook_url", "").strip()
    token = os.getenv("SHEET_WEBHOOK_TOKEN", "").strip() or settings.get("sheet_webhook_token", "").strip()
    if not webhook_url or not token:
        return

    pending_items = load_pending_sheet_rows()
    if pending_items:
        print(f"Retrying {len(pending_items)} pending Google Sheet rows.")
    all_items = pending_items + items

    inserted_total = 0
    unsent = []
    for index in range(0, len(all_items), SHEET_BATCH_SIZE):
        chunk = all_items[index:index + SHEET_BATCH_SIZE]
        payload = json.dumps({
            "token": token,
            "items": [item.as_dict() for item in chunk],
        }).encode("utf-8")

        request = urllib.request.Request(
            webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                response_body = response.read().decode("utf-8", errors="replace")
                if response.status >= 400:
                    raise RuntimeError(response_body)
                result = json.loads(response_body)
                if not result.get("ok"):
                    raise RuntimeError(f"Google Sheet rejected the update: {result}")
                inserted_total += int(result.get("inserted", 0))
        except Exception as error:
            print(f"Google Sheet batch failed and will be retried later: {error}")
            unsent.extend(all_items[index:])
            break
    save_pending_sheet_rows(unsent)
    print(f"Google Sheet inserted {inserted_total} rows.")
    if unsent:
        print(f"Pending Google Sheet rows: {len(unsent)}")


def collect_news() -> list[NewsItem]:
    if not MODEL_PATH.exists():
        raise SystemExit("Model not found. Run python make_sample_data.py and python train.py first.")

    model = MultimodalFakeNewsDetector.load(MODEL_PATH)
    sources = rotate_sources(load_sources())
    seen_urls = load_seen_urls()
    fetched_at = datetime.now(timezone.utc).isoformat()
    collected = []

    failed_sources = 0
    checked_sources = 0
    for source in sources:
        checked_sources += 1
        try:
            raw_items = fetch_source(source)
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as error:
            print(f"Skipped {source['name']}: {error}")
            failed_sources += 1
            continue

        for raw in raw_items:
            if raw["url"] in seen_urls:
                continue
            if not is_recent_news(raw.get("published_at", "")):
                continue
            text = f"{raw['title']} {raw['summary']}".strip()
            prediction = model.predict(text)
            collected.append(NewsItem(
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
            if MAX_ITEMS_PER_RUN > 0 and len(collected) >= MAX_ITEMS_PER_RUN:
                save_seen_urls(seen_urls)
                print(f"Checked {checked_sources}/{len(sources)} sources before reaching row limit.")
                print(f"Failed sources: {failed_sources}")
                return collected

    save_seen_urls(seen_urls)
    print(f"Checked {checked_sources}/{len(sources)} sources.")
    print(f"Failed sources: {failed_sources}")
    return collected


def main() -> None:
    items = collect_news()
    if not items:
        print("No new news items found.")
        return

    append_local_csv(items)
    post_to_google_sheet(items)
    print(f"Saved {len(items)} new news items.")
    print(f"Local backup: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
