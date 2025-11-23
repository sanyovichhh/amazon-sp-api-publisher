import requests
from src.config.constants import DEFINITIONS_PRODUCT_TYPES_URL, MARKETPLACE_ID_US

def get_definitions_product_type(product_type, access_token):
    uri = DEFINITIONS_PRODUCT_TYPES_URL + f"/{product_type}"
    headers = {
        "accept": "application/json",
        "x-amz-access-token":access_token,
    }
    params = {
        "marketplaceIds": MARKETPLACE_ID_US
    }
    response = requests.get(uri, headers=headers, params=params)
    return response.json()

