const SHEET_NAME = 'News Updates';
const SPREADSHEET_ID = '1ozlCW5Iyz-abcQj8omNjX1hOuu6LN93kt0VAukVZwQc';
const SECRET_TOKEN = 'maruf-news-agent-2026';

function doPost(e) {
  const payload = JSON.parse(e.postData.contents);

  if (payload.token !== SECRET_TOKEN) {
    return ContentService
      .createTextOutput(JSON.stringify({ ok: false, error: 'Unauthorized token' }))
      .setMimeType(ContentService.MimeType.JSON);
  }

  const spreadsheet = SpreadsheetApp.openById(SPREADSHEET_ID);
  let sheet = spreadsheet.getSheetByName(SHEET_NAME);

  if (!sheet) {
    sheet = spreadsheet.insertSheet(SHEET_NAME);
  }

  const headers = [
    'Fetched At',
    'Published At',
    'Source',
    'Title',
    'Summary',
    'URL',
    'Predicted Label',
    'Fake Probability'
  ];

  if (sheet.getLastRow() === 0) {
    sheet.appendRow(headers);
  }

  const existingUrls = new Set();
  if (sheet.getLastRow() > 1) {
    const urlValues = sheet.getRange(2, 6, sheet.getLastRow() - 1, 1).getValues();
    urlValues.forEach(row => existingUrls.add(row[0]));
  }

  const rows = [];
  payload.items.forEach(item => {
    if (!existingUrls.has(item.url)) {
      rows.push([
        item.fetched_at,
        item.published_at,
        item.source,
        item.title,
        item.summary,
        item.url,
        item.predicted_label,
        item.fake_probability
      ]);
    }
  });

  if (rows.length > 0) {
    sheet.getRange(sheet.getLastRow() + 1, 1, rows.length, headers.length).setValues(rows);
  }

  return ContentService
    .createTextOutput(JSON.stringify({ ok: true, inserted: rows.length }))
    .setMimeType(ContentService.MimeType.JSON);
}
