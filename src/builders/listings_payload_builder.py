from src.config.constants import MARKETPLACE_ID_US

def build_payload(schema, product, product_type, requirements, marketplace_id=MARKETPLACE_ID_US, language_tag="en_US", currency="USD"):
    title = product["title"]

    payload = {
        "productType": product_type,
        "requirements": requirements,
    }

    def _attr(val, lang=False):
        if not val: return []
        item = {"value": val, "marketplace_id": marketplace_id}
        if lang: item["language_tag"] = language_tag
        return [item]

    def _img(url):
        return [{"media_location": url, "marketplace_id": marketplace_id}] if url else []

    def _bullets():
        points = []
        for key in ["bullet 1", "bullet 2", "bullet 3", "bullet 4", "bullet5"]:
            val = product.get(key)
            if val:
                points.append({
                    "value": val,
                    "language_tag": language_tag,
                    "marketplace_id": marketplace_id
                })
        return points

    attributes = {
        "externally_assigned_product_identifier": [{
            "type": "upc",
            "value": str(product.get("upc")),
            "marketplace_id": marketplace_id
        }] if product.get("upc") else [],
        
        "product_description": _attr(product.get("product description"), lang=True),
        "item_name": _attr(title, lang=True),
        "bullet_point": _bullets(),
        
        "part_number": _attr(product.get("MPN/Model Part Number")),
        "color": _attr(product.get("Color"), lang=True),
        "model_name": _attr(product.get("Model Name/Model"), lang=True),
        
        "fulfillment_availability": [{
            "fulfillment_channel_code": "DEFAULT",
            "quantity": int(product.get("stock", 0) or 0),
            "lead_time_to_ship_max_days": int(product.get("handling-time", 1) or 1)
        }],
        
        "purchasable_offer": [{
            "marketplace_id": marketplace_id,
            "currency": currency,
            "our_price": [{"schedule": [{"value_with_tax": float(product.get("price amazon", 0) or 0)}]}]
        }],
        
        "merchant_shipping_group": _attr(product.get("merchant_shipping_group_name")),
        
        "main_product_image_locator": _img(product.get("image1")),
        "other_product_image_locator_1": _img(product.get("image2")),
        "other_product_image_locator_2": _img(product.get("image3")),
        "other_product_image_locator_3": _img(product.get("image4")),
    }

    attr = schema['properties']
    fields_to_remove = [field for field in list(attributes.keys()) if field not in attr]
    for field in fields_to_remove:
        del attributes[field]

    for field_name in list(attributes.keys()):
        if field_name in attr:
            field_props = attr[field_name]
            if field_props.get('type') == "array" and not isinstance(attributes[field_name], list):
                attributes[field_name] = [attributes[field_name]] if attributes[field_name] is not None else []

    payload["attributes"] = attributes
    return payload
