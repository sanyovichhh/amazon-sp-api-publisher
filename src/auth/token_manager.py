import requests
from src.config.settings import Settings
from src.config.constants import AMAZON_AUTH_URL


def get_access_token(settings: Settings) -> str:
    """
    Generates an access token for Selling Partner Api
    """

    headers = {"Accept": "application/json"}
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": settings.REFRESH_TOKEN,
        "client_id": settings.LWA_APP_ID,
        "client_secret": settings.LWA_CLIENT_SECRET
    }

    auth_response = requests.post(AMAZON_AUTH_URL, data=payload)
    access_token = auth_response.json()["access_token"]
    return access_token
