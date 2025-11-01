from logger import logger
import os
import re
import google.generativeai as genai
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-pro")

def generate_content_from_gemini():
    todays_date = datetime.now().strftime("%Y-%m-%d")

    prompt = f"""
                Give 2 verified global tech news updates as of {todays_date}, focusing on major companies 
                (MAGNATE or S3AINT group — Microsoft, Apple, Google, Nvidia, Amazon, Tesla, Samsung, Intel, TSMC, etc.) and major AI companies like OpenAI, DeepSeek, Gemini, Perplexity, Replit, etc...
                Format: ("Headline", "Summary <60 words", "Hashtags").
            """

    try:
        response = model.generate_content(prompt)
        text_response = response.text.strip()

        # Clean up any markdown wrapping
        if text_response.startswith("```"):
            text_response = re.sub(r"^```[a-zA-Z]*|```$", "", text_response).strip()

        # Regex pattern to capture each ("headline", "summary", "hashtags") group
        pattern = r'\("([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\)'
        matches = re.findall(pattern, text_response)

        news_items = []
        for match in matches:
            headline, summary, tags = match
            news_items.append((headline.strip(), summary.strip(), tags.strip()))

        if news_items:
            return news_items
        else:
            return []

    except Exception as e:
        logger.error(f"Error while fetching from Gemini: {e}")
        return []    


if __name__ == "__main__":
    result = generate_content_from_gemini()
    print(result)
