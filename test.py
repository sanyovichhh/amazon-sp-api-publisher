import requests
from src.sheets.google_sheets_reader import get_products
from src.config.settings import Settings
from src.auth.token_manager import get_access_token
from src.product_types.finder import get_product_type
from src.product_types.schema_loader import get_definitions_product_type
from src.builders.listings_payload_builder import build_payload
from src.product_types.schema_validator import validate_payload
from formating_producr_title import clean_title_for_amazon


STOP_WORDS = {
    "for", "fits", "fit", "replaces", "replacement", "with", "part",
    "number", "no", "compatible", "the", "ge", "general", "electric"
}



data = get_products()

settings = Settings()
access_token = get_access_token(settings)


# prType = get_product_type(data[3], access_token)[0]["name"]
#
# schema = get_definitions_product_type(prType, access_token)['schema']
# schema_url = schema['link']['resource']
# response = requests.get(schema_url)
#
# print(build_payload(response.json()))

# 



for row in data:
    productType = get_product_type(row["title"], access_token)['productTypes']
    if not productType:
        formated_title = clean_title_for_amazon(row["title"])
        productType = get_product_type(formated_title, access_token)['productTypes']
        if not productType:
            productType = get_product_type(formated_title.title(), access_token)['productTypes']
    if productType:
        schema = get_definitions_product_type(productType[0]["name"], access_token)['schema']
        schema_json = requests.get(schema['link']['resource']).json()
        # print(schema_json)
        payload = build_payload(schema_json, row, productType, "a")
        print(validate_payload(payload, schema_json))
        print()

    
    
        







#
# search_url = 
#
# headers = {
#     "accept": "application/json",
#     "x-amz-access-token":access_token,
# }
#
# params = {"marketplaceIds": "ATVPDKIKX0DER",
#           "itemName": "Door strike"}
#
# response = rq.get(search_url, headers=headers, params=params)
# print(response.json())