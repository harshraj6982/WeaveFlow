import gspread
import json
from logger import logger
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import os

def connect_to_sheet():
    try:
        scope = ["https://spreadsheets.google.com/feeds",
                 "https://www.googleapis.com/auth/drive"]

        creds = None

        # Try local credentials file first
        creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if creds_path and os.path.exists(creds_path):
            creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
            logger.info("Loaded Google credentials from local file.")
        else:
            # Try to load from GitHub secret
            creds_json = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            if not creds_json:
                raise FileNotFoundError("Google credentials not found (local or secret).")

            creds_dict = json.loads(creds_json)
            creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
            logger.info("Loaded Google credentials from environment secret.")

        client = gspread.authorize(creds)

        sheet_id = os.getenv("GOOGLE_SHEET_ID")
        if not sheet_id:
            raise ValueError("GOOGLE_SHEET_ID not found in environment.")

        sheet = client.open_by_key(sheet_id).sheet1
        logger.info("Connected to Google Sheet successfully.")
        return sheet

    except Exception as e:
        logger.error(f"Error connecting to Google Sheets: {e}")
        return None

    
def update_generated_content(row_index, summary, tags):
    
    try:
        sheet = connect_to_sheet()
        if not sheet:
            logger.error("Google Sheet connection failed while updating content.")
            return False

        # Update Summary and Tags cells1
        sheet.update_cell(row_index, 4, summary)  # Summary column
        sheet.update_cell(row_index, 5, tags)     # Tags column
        sheet.update_cell(row_index, 6, "generated")  # Status column

        logger.info(f"Updated row {row_index} with Gemini-generated summary and tags.")
        return True

    except Exception as e:
        logger.exception(f"Error updating generated content in Google Sheet: {e}")
        return False


if __name__ == "__main__":

    # Test update
    logger.info("🧪 Testing content update...")
    success = update_generated_content(2, "AI explains gravity and its effect on space.", "#AI #Science #Learning")
    logger.info(f"Update status: {'Success' if success else 'Failed'}")
