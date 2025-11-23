SPREADSHEET_FIELDS = {
    'sku', 'price', 'stock', 'handling_time', 'merchant_shipping_group_name',
    'externally_assigned_product_identifier',
    'color',
    'model_name',
    'item_name',
    'product_description',
    'bullet_point',
    'main_product_image_locator',
    'other_product_image_locator_1',
    'other_product_image_locator_2',
    'other_product_image_locator_3',
    'other_product_image_locator_4',
    'fulfillment_availability',
    'purchasable_offer',
}

def is_spreadsheet_field(field_name):
    """
    Check if a field is one of the fields we get from the spreadsheet.
    """
    if field_name in SPREADSHEET_FIELDS:
        return True
    
    field_lower = field_name.lower()
    if any(spread_field in field_lower for spread_field in 
           ['bullet_point', 'image', 'product_description', 'item_name']):
        return True
    
    return False

