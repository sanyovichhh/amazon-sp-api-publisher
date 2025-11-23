from re import A
import requests, os, json, time
from src.sheets.google_sheets_reader import get_products
from src.config.settings import Settings
from src.auth.token_manager import get_access_token
from src.product_types.finder import get_product_type
from src.product_types.schema_loader import get_definitions_product_type
from src.builders.listings_payload_builder import build_payload
from src.product_types.schema_validator import validate_payload
from src.utils.title_formatter import clean_title_for_amazon
from dotenv import find_dotenv, load_dotenv 
from src.config.constants import SP_API_NA_BASE_URL, FEEDS_DOCUMENTS_URL, MARKETPLACE_ID_US
from src.spapi.feeds_client import create_feed, get_feed_status

dotenv_path = find_dotenv()
load_dotenv(dotenv_path)

SHEET_ID = os.getenv("SHEET_ID")
SETTINGS = Settings()
ACCESS_TOKEN = get_access_token(SETTINGS)
DATA = get_products(SHEET_ID)
print(ACCESS_TOKEN)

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
            feedDocument = requests.post(FEEDS_DOCUMENTS_URL, headers=headers, json=body)
            url = feedDocument.json()['url']
            
            
            upload_headers = {"Content-Type": "application/json; charset=UTF-8"}
            response = requests.put(url, headers=upload_headers, data=json.dumps(payload))
            response.raise_for_status()
            feed = create_feed(SP_API_NA_BASE_URL, ACCESS_TOKEN, feedDocument.json()['feedDocumentId'], [MARKETPLACE_ID_US])             
            if "feedId" in feed:
                feedId = feed["feedId"]
                print(f"Feed ID: {feedId} submitted. Waiting for processing...")
                
                while True:
                    status = get_feed_status(SP_API_NA_BASE_URL, ACCESS_TOKEN, feedId)
                    processing_status = status["processingStatus"]
                    
                    if processing_status in ["DONE", "CANCELLED", "FATAL"]:
                        print(f"Final Status: {processing_status}")
                        if processing_status == "DONE":
                            pass
                        break
                    
                    print(f"Status: {processing_status}... waiting 15s")
                    time.sleep(15)
            else:
                print(f"Feed is not created for {row['title']}")
            print("--------------------------------")
        
        else:
            print(f"Payload is not valid for {row['title']}")
            print("--------------------------------")