import requests
from src.config.constants import FEEDS_URL

def create_feed(api_base: str, access_token: str, feed_document_id: str, marketplace_ids: list[str], feed_type: str = "JSON_LISTINGS_FEED") -> str:
    headers = {
        "x-amz-access-token": access_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    body = {
        "feedType": feed_type,
        "marketplaceIds": marketplace_ids,
        "inputFeedDocumentId": feed_document_id
    }
    resp = requests.post(FEEDS_URL, headers=headers, json=body)
    return resp.json()

def get_feed_status(api_base: str, access_token: str, feed_id: str) -> str:
    url = f"{FEEDS_URL}/{feed_id}"
    headers = {
        "x-amz-access-token": access_token,
        "Accept": "application/json"
    }
    resp = requests.get(url, headers=headers)
    return resp.json()
      