import requests
from src.config.constants import DEFINITIONS_PRODUCT_TYPES_URL, MARKETPLACE_ID_US


def get_product_type(product_title: str, access_token: str) -> dict:

    headers = {
        "accept": "application/json",
        "x-amz-access-token": access_token,
    }

    params = {
        "marketplaceIds": MARKETPLACE_ID_US,
        "itemName": product_title
    }
    response = requests.get(DEFINITIONS_PRODUCT_TYPES_URL, headers=headers, params=params)
    return response.json()
    
