# Explainable Multimodal Fake News Detection

This is a working thesis starter project for fake news detection using:

- news text
- attached image features
- a simple explainable classifier
- a local browser app

The project is intentionally lightweight so it can run on a normal laptop without downloading large transformer models. Later, you can upgrade the model to BERT, ResNet, ViT, or Hugging Face models for the final thesis version.

## Project Structure

```text
.
├── app.py                  # Local web app
├── train.py                # Trains the model
├── make_sample_data.py     # Creates sample text + image data
├── src/
│   └── multimodal_detector.py
├── data/
│   └── sample/
│       ├── news.csv
│       └── images/
└── models/
    └── multimodal_model.json
```

## Quick Start

Use the bundled Python from Codex, or your own Python 3.10+.

```powershell
python make_sample_data.py
python train.py
python app.py
```

Then open:

```text
http://127.0.0.1:8000
```

## Live News Agent

The project also includes a news updater:

```powershell
python news_agent.py
```

It reads RSS sources from:

```text
config/news_sources.json
```

It also reads publisher-domain sources from:

```text
config/news_publishers.json
```

That file currently includes:

- top 10 Bangladesh publishers
- top 10 American publishers
- 200 worldwide publishers

For publisher-domain sources, the agent uses Google News RSS searches such as `site:publisher.com`. This is more reliable for broad monitoring because many publishers do not provide stable public RSS feeds.

By default, each run checks every configured source and has no row cap. It appends new rows only and does not erase old data. You can change those limits:

```powershell
$env:NEWS_AGENT_MAX_SOURCES="0"
$env:NEWS_AGENT_MAX_ITEMS="0"
python news_agent.py
```

Use `NEWS_AGENT_MAX_SOURCES="0"` to scan all configured sources and `NEWS_AGENT_MAX_ITEMS="0"` for no item limit. The Google Sheet upload is sent in batches so large updates are less likely to fail.

The live updater filters to recent articles by default:

```powershell
$env:NEWS_AGENT_RECENT_HOURS="168"
```

`168` means the last 7 days. Use `0` only if you want the live updater to accept older articles too. Failed Google Sheet upload batches are saved in `data/pending_sheet_rows.json` and retried on the next run.

It saves new items to:

```text
data/latest_news.csv
```

Each item is classified by the fake-news model and includes:

- source
- title
- summary
- URL
- predicted label
- fake probability

### Connect Google Sheets

1. Create a Google Sheet.
2. Open Extensions > Apps Script.
3. Paste the code from `scripts/google_sheet_webhook.gs`.
4. Change `CHANGE_THIS_SECRET_TOKEN` to your own private token.
5. Deploy as a Web App.
6. Set access to "Anyone with the link" because the token protects writes.
7. Copy the Web App URL.

Before running the agent, set:

```powershell
$env:SHEET_WEBHOOK_URL="YOUR_APPS_SCRIPT_WEB_APP_URL"
$env:SHEET_WEBHOOK_TOKEN="YOUR_PRIVATE_TOKEN"
python news_agent.py
```

If those two environment variables are missing, the agent still works and saves everything to `data/latest_news.csv`.

## Six-Month Historical Backfill

To collect older news into the same Google Sheet, run:

```powershell
python backfill_news.py
```

Defaults:

- date range: last 183 days
- source batch: 80 publishers per run
- row limit: 500 articles per run
- date window: 14 days at a time

The script remembers progress in:

```text
data/backfill_state.json
```

It also saves a local backup in:

```text
data/historical_news.csv
```

You can control one batch like this:

```powershell
$env:BACKFILL_START_DATE="2025-10-30"
$env:BACKFILL_END_DATE="2026-04-30"
$env:BACKFILL_MAX_SOURCES="120"
$env:BACKFILL_MAX_ITEMS="700"
python backfill_news.py
```

## Dataset Format

The training CSV should contain:

```csv
text,image_path,label
"Breaking health claim ...",data/sample/images/fake_01.png,fake
"Government report says ...",data/sample/images/real_01.png,real
```

Labels must be:

- `fake`
- `real`

## Thesis Upgrade Path

This starter project proves the full workflow:

1. collect multimodal data
2. preprocess text and images
3. train a classifier
4. predict fake/real news
5. explain the prediction

For a stronger final thesis, replace the lightweight features with:

- BERT or RoBERTa for text
- ResNet, EfficientNet, or ViT for images
- SHAP/LIME for richer explanations
- FakeNewsNet, GossipCop, or PolitiFact as the dataset
