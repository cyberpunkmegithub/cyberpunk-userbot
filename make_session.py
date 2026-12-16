# Run on your own PC/Termux: pip install telethon ; python make_session.py
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
api_id=int(input("API_ID: ")); api_hash=input("API_HASH: ").strip()
with TelegramClient(StringSession(),api_id,api_hash) as c:
    print("\nSESSION (paste only into Render env, never share):\n")
    print(c.session.save())
