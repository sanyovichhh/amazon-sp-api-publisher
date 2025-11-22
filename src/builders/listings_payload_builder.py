def build_payload(schema, product, product_type, requirements, marketplace_id="ATVPDKIKX0DER", language_tag="en_US", currency="USD"):
    title = product["title"]

    payload = {
        "productType": product_type,
        "requirements": requirements,
    }

    # ONLY the 20 fields from the spreadsheet
    attributes = {
        # Field 1: sku (not used in attributes, used in payload top-level)
        
        # Field 20: upc -> externally_assigned_product_identifier
        "externally_assigned_product_identifier": [{
            "type": "upc",
            "value": str(product["upc"]) if product.get("upc") else "",
            "marketplace_id": marketplace_id
        }],
        
        # Field 10: product description
        "product_description": [{
            "value": product["product description"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }],
        
        # Field 9: title -> item_name
        "item_name": [{
            "value": title,
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }],
        
        # Fields 11-15: bullet 1-5 -> bullet_point
        "bullet_point": [{
            "value": product["bullet 1"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }, {
            "value": product["bullet 2"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }, {
            "value": product["bullet 3"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }, {
            "value": product["bullet 4"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }, {
            "value": product["bullet5"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }],
        
        # Field 6: MPN/Model Part Number -> part_number
        "part_number": [{
            "value": product["MPN/Model Part Number"],
            "marketplace_id": marketplace_id
        }],
        
        # Field 7: Color
        "color": [{
            "value": product["Color"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }],
        
        # Field 8: Model Name/Model -> model_name
        "model_name": [{
            "value": product["Model Name/Model"],
            "language_tag": language_tag,
            "marketplace_id": marketplace_id
        }],
        
        # Fields 3 & 4: stock + handling-time -> fulfillment_availability
        "fulfillment_availability": [{
            "fulfillment_channel_code": "DEFAULT",
            "quantity": int(product["stock"]) if product.get("stock") else 0,
            "lead_time_to_ship_max_days": int(product["handling-time"]) if product.get("handling-time") else 1
        }],
        
        # Field 2: price amazon -> purchasable_offer
        "purchasable_offer": [{
            "marketplace_id": marketplace_id,
            "currency": currency,
            "our_price": [{
                "schedule": [{
                    "value_with_tax": float(product["price amazon"]) if product.get("price amazon") else 1.0
                }]
            }]
        }],
        
        # Field 5: merchant_shipping_group_name
        "merchant_shipping_group": [{
            "value": product["merchant_shipping_group_name"],
            "marketplace_id": marketplace_id
        }] if product.get("merchant_shipping_group_name") else [],
        
        # Field 16: image1 -> main_product_image_locator
        "main_product_image_locator": [{
            "media_location": product["image1"],
            "marketplace_id": marketplace_id
        }] if product.get("image1") else [],
        
        # Field 17: image2 -> other_product_image_locator_1
        "other_product_image_locator_1": [{
            "media_location": product["image2"],
            "marketplace_id": marketplace_id
        }] if product.get("image2") else [],
        
        # Field 18: image3 -> other_product_image_locator_2
        "other_product_image_locator_2": [{
            "media_location": product["image3"],
            "marketplace_id": marketplace_id
        }] if product.get("image3") else [],
        
        # Field 19: image4 -> other_product_image_locator_3
        "other_product_image_locator_3": [{
            "media_location": product["image4"],
            "marketplace_id": marketplace_id
        }] if product.get("image4") else []
        
        # ALL OTHER REQUIRED FIELDS will be auto-filled by the validator with appropriate mock data
    }

    # Note: supplier_declared_has_product_identifier_exemption is NOT in the 20 spreadsheet fields
    # It will be auto-filled by the validator
    
    required = schema['required']
    attr = schema['properties']

    # Спочатку видаляємо поля, яких немає в схемі
    fields_to_remove = [field for field in list(attributes.keys()) if field not in attr]
    for field in fields_to_remove:
        # print(f"❌ Видалено поле '{field}' (немає в схемі)")
        del attributes[field]
    
    # Не додаємо "умовно обов'язкові" поля як порожні значення
    # Це викликає помилки валідації, якщо поля мають обмеження на мінімальну кількість елементів
    # Краще не надсилати поле взагалі, ніж надсилати порожнє значення
    
    print(f"\n📋 Всього полів у схемі: {len(attr)}")
    print(f"📋 Обов'язкових полів: {len(required)}")
    print(f"📋 Наявних полів в attributes: {len(attributes)}")
    
    missing_required = [field for field in required if field not in attributes]
    print(f"⚠️  Відсутніх обов'язкових полів: {len(missing_required)}\n")
    
    # Обробляємо обов'язкові поля (показуємо попередження про відсутні)
    for field_name in required:
        if field_name not in attributes:
            # Не додаємо порожні значення автоматично, це зробить валідатор
            # print(f"⚠️  Відсутнє обов'язкове поле: '{field_name}' - буде автоматично заповнено валідатором")
            pass
    
    # Перевіряємо ВСІ поля в attributes і приводимо їх до правильного типу
    for field_name in list(attributes.keys()):
        if field_name in attr:
            field_props = attr[field_name]
            field_type = field_props.get('type', None)
            
            # Якщо поле має бути масивом, але воно не є масивом, перетворюємо його
            if field_type == "array" and not isinstance(attributes[field_name], list):
                if attributes[field_name] is not None:
                    attributes[field_name] = [attributes[field_name]]
                else:
                    attributes[field_name] = []
                print(f"🔄 Перетворено '{field_name}' в масив")
    
    payload["attributes"] = attributes
    return payload
