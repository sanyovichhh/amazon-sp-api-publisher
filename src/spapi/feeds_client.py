import requests

def create_feed(api_base: str, access_token: str, feed_document_id: str, marketplace_ids: list[str], feed_type: str = "JSON_LISTINGS_FEED") -> str:
    url = f"{api_base}/feeds/2021-06-30/feeds"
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
    resp = requests.post(url, headers=headers, json=body)
    # resp.raise_for_status()
    return resp.json()

def get_feed_status(api_base: str, access_token: str, feed_id: str) -> str:
    url = f"{api_base}/feeds/2021-06-30/feeds/{feed_id}"
    headers = {
        "x-amz-access-token": access_token,
        "Accept": "application/json"
    }
    resp = requests.get(url, headers=headers)
    return resp.json()
      