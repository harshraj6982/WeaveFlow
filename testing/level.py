import requests
import os
from requests_oauthlib import OAuth1
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

auth = OAuth1(
    os.getenv("X_API_KEY"),
    os.getenv("X_API_SECRET"),
    os.getenv("X_ACCESS_TOKEN"),
    os.getenv("X_ACCESS_TOKEN_SECRET")
)

resp = requests.get("https://api.x.com/1.1/account/verify_credentials.json", auth=auth)
print(resp.status_code, resp.text)
print("Access-Level:", resp.headers.get("x-access-level"))
