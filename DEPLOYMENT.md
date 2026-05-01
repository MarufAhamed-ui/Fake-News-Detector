# Deploy the Fake News Detector

The easiest deployment option is Render.

## Render Steps

1. Create a GitHub repository.
2. Upload/push this project to GitHub.
3. Go to Render.
4. Click **New > Web Service**.
5. Connect your GitHub repository.
6. Use these settings:

```text
Environment: Python
Build command: pip install -r requirements.txt
Start command: python app.py
```

7. Click **Deploy Web Service**.

Render will give you a public URL that anyone can use.

## Important Files

- `requirements.txt`: Python packages
- `Procfile`: web start command
- `render.yaml`: Render configuration
- `models/multimodal_model.json`: trained detector
- `data/latest_news.csv`: reference news links
- `data/historical_news.csv`: historical references

## Notes

The deployed app lets people test the detector in the browser. The Google Sheet news updater is separate and can keep running from Google Apps Script.

If the app becomes slow because `data/latest_news.csv` is large, reduce the deployed CSV size or use a database later.

