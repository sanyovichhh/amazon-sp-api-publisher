import requests, os, json
from src.sheets.google_sheets_reader import get_products
from src.config.settings import Settings
from src.auth.token_manager import get_access_token
from src.product_types.finder import get_product_type
from src.product_types.schema_loader import get_definitions_product_type
from src.builders.listings_payload_builder import build_payload
from src.product_types.schema_validator import validate_payload
from formating_producr_title import clean_title_for_amazon
from dotenv import find_dotenv, load_dotenv 
from src.spapi.feeds_client import create_feed, get_feed_status

dotenv_path = find_dotenv()
load_dotenv(dotenv_path)

SHEET_ID = os.getenv("SHEET_ID")
SETTINGS = Settings()
ACCESS_TOKEN = get_access_token(SETTINGS)
DATA = get_products(SHEET_ID)



# prType = get_product_type(data[3], access_token)[0]["name"]
#
# schema = get_definitions_product_type(prType, access_token)['schema']
# schema_url = schema['link']['resource']
# response = requests.get(schema_url)
#
# print(build_payload(response.json()))

# 



for row in DATA:
    productType = get_product_type(row["title"], ACCESS_TOKEN)['productTypes']
    if not productType:
        formated_title = clean_title_for_amazon(row["title"])
        productType = get_product_type(formated_title, ACCESS_TOKEN)['productTypes']
        if not productType:
            productType = get_product_type(formated_title.title(), ACCESS_TOKEN)['productTypes']
    if productType:
        schema = get_definitions_product_type(productType[0]["name"], ACCESS_TOKEN)['schema']
        schema_json = requests.get(schema['link']['resource']).json()

        payload = build_payload(schema_json, row, productType, "a")
        validation = validate_payload(payload, schema_json)
        if payload:
            headers = {
                "accept": "application/json",
                "x-amz-access-token": ACCESS_TOKEN,
            }
            body = {"contentType": "application/json; charset=UTF-8"}
            feedDocument = requests.post(f"https://sellingpartnerapi-na.amazon.com/feeds/2021-06-30/documents", headers=headers, json=body)
            url = feedDocument.json()['url']
            
            
            upload_headers = {"Content-Type": "application/json; charset=UTF-8"}
            response = requests.put(url, headers=upload_headers, data=json.dumps(payload))
            response.raise_for_status()
            feed = create_feed("https://sellingpartnerapi-na.amazon.com", ACCESS_TOKEN, feedDocument.json()['feedDocumentId'], ["ATVPDKIKX0DER"])             
            
            if "feedId" in feed:
                feedId = feed["feedId"]
                status = get_feed_status("https://sellingpartnerapi-na.amazon.com", ACCESS_TOKEN, feedId)
                print(status)
            print("--------------------------------")
        
        else:
            print(f"❌ Payload is not valid for {row['title']}")
            print("--------------------------------")

#
#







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