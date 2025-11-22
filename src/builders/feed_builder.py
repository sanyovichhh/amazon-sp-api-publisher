

def create_feed(product_type, payload, requirements="LIST"):
    feed = {
        "product_type": product_type,
        "requirements": requirements,
        "attributes": payload["attributes"],
    }
    return feed
