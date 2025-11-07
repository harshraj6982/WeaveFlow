import os
import re
import time
from dotenv import load_dotenv
from datetime import datetime
from gemini_handler import find_next_ready_headline , generate_content_from_gemini
from sheet_handler import update_generated_content
from logger import logger
from x_posting_handler import post_to_x


load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

def main():
    logger.info("Starting Loom Automation Workflow")

    # Step 1: Find next ready headline
    try:
        logger.info("Searching for next 'ready' headline in Google Sheet...")
        result = find_next_ready_headline()
        if not result:
            logger.warning("No ready headline found — stopping execution.")
            return

        row_index, row_data = result
        headline = row_data[2]
        logger.info(f"Found headline (Row {row_index}): {headline}")

    except Exception as e:
        logger.exception(f"Error fetching headline from sheet: {e}")
        return

    # Step 2: Generate content for the found headline
    try:
        logger.info("Generating content using Gemini AI...")

        ai_response = generate_content_from_gemini(headline)
        if not ai_response:
            logger.warning("Gemini failed to generate content.")
            return

        try:
            gen_headline, summary, tags = ai_response
            logger.info(f"✅ Content generated successfully for '{headline}'")
        except Exception as e:
            logger.error(f"Invalid response format from Gemini: {e}")
            return

    except Exception as e:
        logger.exception(f"Error during Gemini content generation: {e}")
        return

    # Step 3: Update the Google Sheet with the generated content
    try:
        logger.info("Updating generated summary & tags to Google Sheet...")
        updated = update_generated_content(row_index, summary, tags)
        if not updated:
            logger.error("Failed to update Google Sheet.")
            return
        logger.info("✅ Google Sheet updated successfully.")
    except Exception as e:
        logger.exception(f"Error updating Google Sheet: {e}")
        return

    # Step 4: Wait for sync
    logger.info("Waiting 5 seconds for Google Sheet sync...")
    time.sleep(5)

    # Step 5: Post to X (Twitter)
    try:
        logger.info("Posting generated content to X...")
        post_result = post_to_x(gen_headline, summary, tags, row_index=row_index)
        if post_result and post_result.get("status") == "simulated":
            logger.info("✅ Simulation mode active — no actual post made.")
        elif post_result and post_result.get("status") == "success":
            logger.info("✅ Successfully posted to X.")
        else:
            logger.warning("⚠️ Post may not have completed successfully.")
    except Exception as e:
        logger.exception(f"Error posting to X: {e}")

    logger.info(f"Workflow completed successfully at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("Loom Automation Workflow End.")


if __name__ == "__main__":
    main()