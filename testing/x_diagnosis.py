# src/x_diag.py
import os
from dotenv import load_dotenv
import tweepy

load_dotenv()

print("ENV VARS:")
print("X_API_KEY set:", bool(os.getenv("X_API_KEY")))
print("X_API_SECRET set:", bool(os.getenv("X_API_SECRET")))
print("X_ACCESS_TOKEN set:", bool(os.getenv("X_ACCESS_TOKEN")))
print("X_ACCESS_TOKEN_SECRET set:", bool(os.getenv("X_ACCESS_TOKEN_SECRET")))

client = tweepy.Client(
    consumer_key=os.getenv("X_API_KEY"),
    consumer_secret=os.getenv("X_API_SECRET"),
    access_token=os.getenv("X_ACCESS_TOKEN"),
    access_token_secret=os.getenv("X_ACCESS_TOKEN_SECRET"),
    return_type=dict
)

try:
    me = client.get_me(user_auth=True)
    print("get_me() success:", me)
except Exception as e:
    print("get_me() failed:", repr(e))
