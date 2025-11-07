# src/x_post_test.py
import os, time
from dotenv import load_dotenv
import tweepy

load_dotenv()

client = tweepy.Client(
    consumer_key=os.getenv("X_API_KEY"),
    consumer_secret=os.getenv("X_API_SECRET"),
    access_token=os.getenv("X_ACCESS_TOKEN"),
    access_token_secret=os.getenv("X_ACCESS_TOKEN_SECRET"),
    return_type=dict
)

text = '''From Current to Motion!
An electric current turns a wire coil into an electromagnet. Placed near another magnet, the forces of attraction & repulsion make the coil spin! This simple principle powers your blender, EV, and countless other devices.
#ElectricMotor #Physics #Hello #Cat'''
try:
    resp = client.create_tweet(text=text, user_auth=True)
    print("create_tweet response:", resp)
except Exception as e:
    # Try to show raw HTTP details if available
    print("create_tweet failed:", repr(e))
    if hasattr(e, "response"):
        try:
            print("e.response.status_code:", e.response.status_code)
            print("e.response.text:", e.response.text)
        except Exception:
            pass
