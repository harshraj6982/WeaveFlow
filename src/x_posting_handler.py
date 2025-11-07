import os
import re
import tweepy
from dotenv import load_dotenv
from sheet_handler import connect_to_sheet
from logger import get_logger

# Initialize logger
logger = get_logger("x_handler")

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# Twitter API credentials
CONSUMER_KEY = os.getenv("X_API_KEY")
CONSUMER_SECRET = os.getenv("X_API_SECRET")
ACCESS_TOKEN = os.getenv("X_ACCESS_TOKEN")
ACCESS_TOKEN_SECRET = os.getenv("X_ACCESS_TOKEN_SECRET")

# Simulation mode (True = only log, don’t actually post)
SIMULATE_MODE = False

def build_post_text(headline, summary, tags):

    return f"{headline}\n{summary}\n{tags}"

def ensure_tweet_length_under_limit(text: str, limit: int = 275):
    
    trimmed = False
    hashtags = re.findall(r"#\w+", text)

    while len(text) > limit and hashtags:
        # Remove the last hashtag and any trailing whitespace
        last_tag = hashtags.pop()
        text = re.sub(rf"\s*{re.escape(last_tag)}\b", "", text).strip()
        trimmed = True

    # If still too long, truncate gracefully
    if len(text) > limit:
        text = text[:limit - 1].rstrip() + "…"
        trimmed = True

    return text, trimmed

def post_to_x(headline: str, summary: str, tags: str, row_index: int = None):
    
    text = build_post_text(headline, summary, tags)

    text, was_trimmed = ensure_tweet_length_under_limit(text, limit=275)
    if was_trimmed:
        logger.warning(f"Tweet exceeded limit — trimmed to {len(text)} chars.")
    else:
        logger.info(f"Tweet length OK ({len(text)} chars).")

    if SIMULATE_MODE:
        logger.info("💡 Simulation mode active — tweet not actually posted:\n%s", text)
        return {"status": "simulated", "tweet_text": text}

    try:
        client = tweepy.Client(
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            access_token=ACCESS_TOKEN,
            access_token_secret=ACCESS_TOKEN_SECRET,
            return_type=dict,
        )
        logger.info("✅ Tweepy Client (v2) initialized successfully.")
        
        resp = client.create_tweet(text=text, user_auth=True)
        tweet_id = resp.get("data", {}).get("id")

        if tweet_id:
            logger.info(f"✅ Tweet posted successfully (v2). id={tweet_id}")
            if row_index:
                try:
                    sheet = connect_to_sheet()
                    sheet.update_cell(row_index, 6, "posted")   # F column (Status)
                    sheet.update_cell(row_index, 7, tweet_id)  # G column (Tweet ID)
                    logger.info(f"Updated Google Sheet → Row {row_index} marked as posted (Tweet ID: {tweet_id}).")
                except Exception as sheet_err:
                    logger.error(f"Failed to update Google Sheet after post: {sheet_err}")

            return {"status": "success", "tweet_id": tweet_id}
        else:
            logger.warning("⚠️ Tweet post response did not contain an ID: %s", resp)
            return {"status": "unknown", "response": resp}

    except Exception as e:
        logger.exception("❌ Error posting to X: %s", e)
        if hasattr(e, "response"):
            try:
                logger.error("HTTP %s\n%s", e.response.status_code, e.response.text)
            except Exception:
                pass
        return {"status": "error", "message": str(e)}
    
if __name__ == "__main__":

    print(post_to_x("Test headline", "This is a test summary", "#AI #Tech"))