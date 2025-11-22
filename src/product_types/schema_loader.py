import requests

url = "https://sellingpartnerapi-na.amazon.com/definitions/2020-09-01/productTypes"

def get_definitions_product_type(product_type, access_token):
    uri = url + f"/{product_type}"
    headers = {
        "accept": "application/json",
        "x-amz-access-token":access_token,
    }
    params = {
        "marketplaceIds": "ATVPDKIKX0DER"
    }
    response = requests.get(uri, headers=headers, params=params)
    return response.json()

