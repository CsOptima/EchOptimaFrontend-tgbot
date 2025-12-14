import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
SITE_URL = os.getenv('SITE_URL')
MAX_ATTEMPTS = 3

HELLO_IMAGE_URL = "https://picsum.photos/600/400"

API_URL = SITE_URL + os.getenv('POST_API_URL')
SOCIAL=os.getenv('SOCIAL')
CLUB_ID=os.getenv('CLUB_ID')

WELCOME_IMAGE_PATH=os.getenv('WELCOME_IMAGE_PATH')
