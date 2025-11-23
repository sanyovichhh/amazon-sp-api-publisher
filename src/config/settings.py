import os
from dotenv import find_dotenv, load_dotenv 

dotenv_path = find_dotenv()
load_dotenv(dotenv_path)

class Settings():
    """
    Settings for the application.
    """
    def __init__(self):
        self.LWA_APP_ID = os.getenv("LWA_APP_ID")
        self.LWA_CLIENT_SECRET = os.getenv("LWA_CLIENT_SECRET")
        self.REFRESH_TOKEN = os.getenv("REFRESH_TOKEN")





