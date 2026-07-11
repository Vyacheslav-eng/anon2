import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
BOT_USERNAME = os.getenv("BOT_USERNAME")

MODERATOR_IDS = [
    int(x)
    for x in os.getenv("MODERATOR_IDS", "").split(",")
    if x
]