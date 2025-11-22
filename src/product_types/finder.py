import requests


def get_product_type(product_title: str, access_token: str) -> dict:
    url = "https://sellingpartnerapi-na.amazon.com/definitions/2020-09-01/productTypes"

    headers = {
        "accept": "application/json",
        "x-amz-access-token": access_token,
    }

    params = {
        "marketplaceIds": "ATVPDKIKX0DER",
        "itemName": product_title
    }
    response = requests.get(url, headers=headers, params=params)
    return response.json()
    
