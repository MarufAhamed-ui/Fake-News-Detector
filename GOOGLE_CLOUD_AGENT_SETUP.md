# Google 24/7 News Agent Setup

Use this when you want the news updater to run from Google, even when your PC is off.

## Important

Google Apps Script cannot run the local Python AI model. This Google version collects news 24/7 and writes a lightweight review score. Your local app can still run the stronger Python model when your PC is on.

## Sheet Name

Keep this:

```js
const SHEET_NAME = 'News Updates';
```

This is the tab name inside your spreadsheet. You do not need to rename your spreadsheet file.

## Steps

1. Open your Google Sheet.
2. Go to **Extensions > Apps Script**.
3. Delete the old script code.
4. Paste all code from:

```text
scripts/google_cloud_news_agent.gs
```

5. Click **Save**.
6. In the function dropdown near the Run button, choose:

```text
setupThirtyMinuteNewsTrigger
```

7. Click **Run**.
8. Google will ask for authorization. Approve it.

After that, Google will run:

```text
updateLatestNewsFromGoogle
```

every 30 minutes.

## What It Creates

- `News Updates` tab: news rows
- `Agent Log` tab: run history, inserted rows, and source errors

## How It Works

The script checks 80 publisher domains per run. There are 220 domains, so it cycles through all sources across multiple runs. This avoids Google Apps Script timeouts while still running 24/7.

It does not erase old rows. It skips duplicate URLs.

