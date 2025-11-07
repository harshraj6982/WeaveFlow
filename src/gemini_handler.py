from logger import logger
import os
import re
from sheet_handler import connect_to_sheet
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-pro")

def find_next_ready_headline():
    
    try:
        sheet = connect_to_sheet()
        if not sheet:
            logger.error("Failed to connect to Google Sheet.")
            return None

        all_rows = sheet.get_all_values()
        if len(all_rows) <= 1:
            logger.warning("No data rows found in sheet.")
            return None

        # Expected columns: ID | Date | Headline | Summary | Tags | Status 
        for idx, row in enumerate(all_rows[1:], start=2):
            if len(row) < 6:
                continue

            summary = row[3].strip()
            status = row[5].strip().lower()

            if summary == "" and status in ("ready", "pending"):
                logger.info(f"Found headline to generate (row {idx}): {row[2]}")
                return idx, row

        logger.exception("No pending or ready headlines found.")
        return None

    except Exception as e:
        logger.exception("Error while finding next ready headline: %s", e)
        return None

def generate_content_from_gemini(headline):

    if not headline:
        logger.exception("Headline not found")
        return

    prompt = f''' Write a short, social media post explaining the working about "{headline}" in this exact format: ("headline", "summary", "hashtags"). The headline should be the same. The summary must be clear, informative, and easy to read. Add real-life examples only if they are relevant and true. Use an educational and engaging tone. Include 3-5 short and relevant hashtags. Output only one result in the exact tuple format, the whole output must be strictly under 270 characters including whitespaces, nothing else. '''

    try:
        response = model.generate_content(prompt)
        text_response = response.text.strip()

        # Clean markdown if present
        if text_response.startswith("```"):
            text_response = text_response.replace("```", "").strip()

        # Normalize quotes
        clean_text = (
            text_response
            .replace("“", "\"").replace("”", "\"")
            .replace("’", "'").replace("‘", "'")
            .replace("`", "'")
            .replace("\n", " ").strip()
        )

        # Relaxed regex for 3-group tuples
        pattern = r'\(["\']?(.*?)["\']?,\s*["\']?(.*?)["\']?,\s*["\']?(.*?)["\']?\)'
        match = re.search(pattern, clean_text)

        if not match:
            # fallback: try 2-group pattern if hashtags merged
            pattern_two = r'\(["\']?(.*?)["\']?,\s*["\']?(.*?)["\']?\)'
            match_two = re.search(pattern_two, clean_text)

            if match_two:
                headline_out, content = match_two.groups()
                # Split hashtags from summary if present
                if "#" in content:
                    parts = content.rsplit("#", 1)
                    summary = parts[0].strip()
                    tags = "#" + parts[1].strip() if len(parts) > 1 else ""
                else:
                    summary = content.strip()
                    tags = ""
                logger.info(f"Generated Content (2-part fallback) for: {headline}")
                return headline_out.strip(), summary.strip(), tags.strip()

            logger.warning(f"Could not parse Gemini output: {text_response}")
            return None

        # Normal 3-part parse
        headline_out, summary, tags = match.groups()
        tags = re.sub(r"['\"\(\)]", "", tags)
        tags = " ".join(tag.strip() for tag in tags.split(",") if tag.strip())

        logger.info(f"Generated Content Successfully for: {headline}")
        return headline_out.strip(), summary.strip(), tags.strip()

    except Exception as e:
        logger.error(f"Error generating content from Gemini: {e}")
        return None



if __name__ == "__main__":
    result = generate_content_from_gemini()
    print(result)
