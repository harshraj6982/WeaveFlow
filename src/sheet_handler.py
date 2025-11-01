import gspread
from logger import logger
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import os

def connect_to_sheet():
    try:
        scope = ["https://spreadsheets.google.com/feeds",
                 "https://www.googleapis.com/auth/drive"]

        # Path to your Google credentials file
        creds_path = os.path.join("config", "credentials", "google_credentials.json")

        # Load credentials
        creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
        client = gspread.authorize(creds)

        # Get Sheet ID from .env
        from dotenv import load_dotenv
        load_dotenv()
        sheet_id = os.getenv("GOOGLE_SHEET_ID")

        sheet = client.open_by_key(sheet_id).sheet1  # first sheet
        return sheet
    except Exception as e:
        logger.error(f"Error connecting to Google Sheets: {e}")
        return None
    
def write_to_sheet(news_items):
    
    sheet = connect_to_sheet()
    if not sheet:
        return

    date_today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        for item in news_items:
            # Support both tuple and dict formats
            if isinstance(item, tuple):
                headline, summary, tags = item
            elif isinstance(item, dict):
                headline = item.get("headline", "")
                summary = item.get("summary", "")
                tags = item.get("tags", "")
            else:
                continue

            row = [date_today, headline, summary, tags]
            sheet.append_row(row)
    except Exception as e:
        logger.error(f"Error Writing to Google Sheets: {e}")

if __name__ == "__main__":

    from datetime import datetime
    
    # sample data similar to what Gemini outputs
    test_data = [
        ("Test Headline 1", "This is a summary for headline 1.", "#AI #News #Tech"),
        ("Test Headline 2", "This is another summary for headline 2.", "#Data #ML #AI")
    ]

    logger.info("🧪 Connecting to Google Sheet...")
    write_to_sheet(test_data)
