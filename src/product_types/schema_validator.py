from jsonschema import validate, ValidationError
import re


# Fields that come from Google Spreadsheet - we validate these strictly
# These map to the 20 fields you get from your spreadsheet
SPREADSHEET_FIELDS = {
    'sku', 'price', 'stock', 'handling_time', 'merchant_shipping_group_name',
    'externally_assigned_product_identifier',  # MPN/Model Part Number / upc
    'color',  # Color
    'model_name',  # Model Name/Model
    'item_name',  # title
    'product_description',  # product description
    'bullet_point',  # bullet 1-5 (array field)
    'main_product_image_locator',  # image1
    'other_product_image_locator_1',  # image2
    'other_product_image_locator_2',  # image3
    'other_product_image_locator_3',  # image4
    'other_product_image_locator_4',  # Not in your list but might be needed
    'fulfillment_availability',  # Contains stock and handling-time
    'purchasable_offer',  # Contains price amazon
}


def get_mock_value_for_field(field_name, field_props, schema_properties, marketplace_id="ATVPDKIKX0DER", language_tag="en_US"):
    """
    Generate appropriate mock data for a field based on its schema properties.
    Handles complex nested structures, selectors, and required fields.
    """
    field_type = field_props.get('type', None)
    
    # Check if field has enum values
    if 'enum' in field_props:
        enum_values = field_props['enum']
        if enum_values:
            # Prefer "safe" values like "not_applicable"
            safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
            for val in enum_values:
                if str(val).lower() in safe_terms:
                    return val
            return enum_values[0]  # Return first valid enum value
            
    # Handle oneOf/anyOf at top level
    if 'oneOf' in field_props or 'anyOf' in field_props:
        schemas = field_props.get('oneOf', field_props.get('anyOf', []))
        if schemas:
            # Try to find a schema with a concrete type (prefer object or string)
            for schema in schemas:
                if schema.get('type') in ['string', 'object', 'array', 'boolean', 'number', 'integer']:
                    return get_mock_value_for_field(field_name, schema, schema_properties, marketplace_id, language_tag)
            # If no concrete type found, just try the first one
            return get_mock_value_for_field(field_name, schemas[0], schema_properties, marketplace_id, language_tag)
    
    # Check for specific field patterns and provide meaningful defaults
    field_lower = field_name.lower()
    
    # Handle arrays with specific item requirements
    if field_type == "array":
        items_schema = field_props.get('items', {})
        min_items = field_props.get('minItems', 0)
        selectors = field_props.get('selectors', [])
        
        # Special handling for GHS in arrays
        if 'ghs' in field_lower:
            # If minItems is not set or 0, force at least 1 for GHS to ensure we provide data
            count = max(1, min_items)
            
            if 'enum' in items_schema:
                 return [items_schema['enum'][0]] * count
            
            if items_schema.get('type') == 'object':
                obj = {}
                item_props = items_schema.get('properties', {})
                
                # Try to fill commonly required GHS fields
                for prop_name, prop_schema in item_props.items():
                    if 'enum' in prop_schema:
                        obj[prop_name] = prop_schema['enum'][0]
                        # Try to find safe value
                        safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
                        for val in prop_schema['enum']:
                            if str(val).lower() in safe_terms:
                                obj[prop_name] = val
                                break
                    elif prop_schema.get('type') == 'string':
                         obj[prop_name] = "not_applicable"
                
                # Fill other required props
                for prop_name in items_schema.get('required', []):
                     if prop_name not in obj:
                          obj[prop_name] = _get_mock_value_for_type(prop_name, item_props.get(prop_name, {}), marketplace_id, language_tag)
                
                return [obj] * count

            if items_schema.get('type') == 'string':
                 return ["not_applicable"] * count

        # Check if items have enum
        if 'enum' in items_schema and min_items > 0:
            # Return array with first enum value repeated for minItems
            return [items_schema['enum'][0]] * min_items
        
        # Check for oneOf/anyOf in items
        if 'oneOf' in items_schema or 'anyOf' in items_schema:
            schemas = items_schema.get('oneOf', items_schema.get('anyOf', []))
            if schemas and min_items > 0:
                # Try to create a valid object from first schema
                first_schema = schemas[0]
                if first_schema.get('type') == 'object':
                    obj = {}
                    # Fill required properties
                    for prop_name, prop_schema in first_schema.get('properties', {}).items():
                        if prop_name in first_schema.get('required', []):
                            if prop_schema.get('type') == 'string':
                                if 'enum' in prop_schema:
                                    obj[prop_name] = prop_schema['enum'][0]
                                else:
                                    obj[prop_name] = "N/A"
                            elif prop_schema.get('type') == 'number':
                                obj[prop_name] = 1.0
                    return [obj] * min_items
        
        # Check if items have a specific type
        item_type = items_schema.get('type', None)
        if min_items > 0:
            if item_type == "object":
                # Build object with all required properties
                obj = {}
                item_props = items_schema.get('properties', {})
                item_required = items_schema.get('required', [])
                
                # Add selector fields first
                if 'marketplace_id' in selectors or 'marketplace_id' in item_required:
                    obj['marketplace_id'] = marketplace_id
                if 'language_tag' in selectors or 'language_tag' in item_required:
                    obj['language_tag'] = language_tag
                
                # Add other required properties
                for prop_name in item_required:
                    if prop_name not in obj:  # Don't overwrite selectors
                        prop_schema = item_props.get(prop_name, {})
                        obj[prop_name] = _get_mock_value_for_type(prop_name, prop_schema, marketplace_id, language_tag)
                
                # If object is empty, add a default value field
                if not obj:
                    obj = {"value": "N/A"}
                
                return [obj] * min_items
            
            elif item_type == "string":
                # Create meaningful mock strings based on field name
                return ["N/A"] * min_items
            else:
                return ["N/A"] * min_items
        
        return []
    
    # Handle strings
    elif field_type == "string":
        if 'pattern' in field_props:
            # For pattern-based strings, provide a safe default
            pattern = field_props['pattern']
            if 'date' in field_lower or 'time' in field_lower:
                return "2025-01-01T00:00:00Z"
        
        # Field-specific defaults
        if 'country' in field_lower:
            return "US"
        elif 'condition' in field_lower:
            return "new_new"
        elif 'currency' in field_lower:
            return "USD"
        elif 'manufacturer' in field_lower or 'brand' in field_lower:
            return "Generic"
        elif 'tax' in field_lower or 'legal' in field_lower:
            return "N/A"
        elif 'format' in field_props:
            fmt = field_props['format']
            if fmt in ['date', 'date-time']:
                return "2025-01-01"
        
        return "N/A"
    
    # Handle numbers
    elif field_type == "number" or field_type == "integer":
        minimum = field_props.get('minimum', 0)
        maximum = field_props.get('maximum', None)
        
        if minimum > 0:
            return minimum
        elif maximum is not None and maximum > 0:
            return min(1, maximum)
        else:
            return 1
    
    # Handle booleans
    elif field_type == "boolean":
        # Check for enum to get default boolean value
        if 'enum' in field_props:
            return field_props['enum'][0]
        return False
    
    # Handle objects
    elif field_type == "object":
        obj = {}
        # Try to fill required properties of the object
        props = field_props.get('properties', {})
        required = field_props.get('required', [])
        
        # Specific handling for 'ghs' (Globally Harmonized System)
        if 'ghs' in field_lower:
             # Try to populate all fields that have enums or simple types
             for prop_name, prop_schema in props.items():
                 if prop_name not in obj:
                     if 'enum' in prop_schema and prop_schema['enum']:
                          # Prefer safe value
                          safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
                          val_to_use = prop_schema['enum'][0]
                          for val in prop_schema['enum']:
                              if str(val).lower() in safe_terms:
                                  val_to_use = val
                                  break
                          obj[prop_name] = val_to_use
                     elif prop_schema.get('type') == 'string':
                          obj[prop_name] = "not_applicable"

        for prop_name in required:
            if prop_name in props and prop_name not in obj:
                prop_schema = props[prop_name]
                obj[prop_name] = _get_mock_value_for_type(prop_name, prop_schema, marketplace_id, language_tag)
        
        # If it's 'ghs', it might need 'classification_class' even if not strictly required by top level
        # or if the auto-fill failed to find the right enum.
        if 'ghs' in field_lower:
             # Check commonly required fields again to be sure
             common_ghs_fields = ['classification_class', 'signal_word', 'pictogram']
             for field in common_ghs_fields:
                 if field in props and field not in obj:
                     prop_schema = props[field]
                     obj[field] = _get_mock_value_for_type(field, prop_schema, marketplace_id, language_tag)

        return obj if obj else {"value": "N/A"}
    
    return None


def _get_mock_value_for_type(prop_name, prop_schema, marketplace_id="ATVPDKIKX0DER", language_tag="en_US"):
    """
    Helper function to get mock value for a property based on its schema.
    """
    prop_type = prop_schema.get('type', 'string')
    prop_name_lower = prop_name.lower()
    
    # Handle $ref references
    if '$ref' in prop_schema:
        ref = prop_schema['$ref']
        if 'marketplace_id' in ref:
            return marketplace_id
        elif 'language_tag' in ref:
            return language_tag
    
    # Handle by type
    if prop_type == 'string':
        if 'enum' in prop_schema:
            # Prefer safe value
            safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
            for val in prop_schema['enum']:
                if str(val).lower() in safe_terms:
                    return val
            return prop_schema['enum'][0]
        elif prop_name == 'marketplace_id':
            return marketplace_id
        elif prop_name == 'language_tag':
            return language_tag
        elif prop_name == 'currency':
            return "USD"
        elif prop_name == 'value':
            return "N/A"
        elif 'format' in prop_schema:
            fmt = prop_schema['format']
            if fmt in ['date', 'date-time']:
                return "2025-01-01"
        # Special handling for specific fields
        if 'brand' in prop_name_lower:
            return "Generic"
        if 'item_type_keyword' in prop_name_lower:
            return "generic-item"
        if 'country_of_origin' in prop_name_lower:
            return "US"
        if 'supplier_declared_dg_hz_regulation' in prop_name_lower:
             # Common enum value for this if available, otherwise a safe default
             if 'enum' in prop_schema:
                 return prop_schema['enum'][0]
             return "not_applicable"

        return "N/A"
    elif prop_type == 'number':
        minimum = prop_schema.get('minimum', 0)
        if minimum > 0:
            return minimum
        return 1.0
    elif prop_type == 'integer':
        minimum = prop_schema.get('minimum', 0)
        if minimum > 0:
            return minimum
        return 1
    elif prop_type == 'boolean':
        if 'enum' in prop_schema:
            return prop_schema['enum'][0]
        return False
    elif prop_type == 'array':
        # Recursively handle nested arrays
        items_schema = prop_schema.get('items', {})
        min_items = prop_schema.get('minItems', 0)
        
        if min_items > 0:
            # Need to generate at least min_items elements
            if 'enum' in items_schema:
                # Array of enum values
                val_to_use = items_schema['enum'][0]
                safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
                for val in items_schema['enum']:
                    if str(val).lower() in safe_terms:
                        val_to_use = val
                        break
                return [val_to_use] * min_items
            elif items_schema.get('type') == 'string':
                return ["N/A"] * min_items
            elif items_schema.get('type') == 'number':
                return [1.0] * min_items
            elif items_schema.get('type') == 'integer':
                return [1] * min_items
            elif items_schema.get('type') == 'object':
                # Recursively handle nested objects
                nested_obj = {}
                for nested_prop_name, nested_prop_schema in items_schema.get('properties', {}).items():
                    if nested_prop_name in items_schema.get('required', []):
                        nested_obj[nested_prop_name] = _get_mock_value_for_type(
                            nested_prop_name,
                            nested_prop_schema,
                            marketplace_id,
                            language_tag
                        )
                return [nested_obj] * min_items
        
        return []
    elif prop_type == 'object':
        # Recursively handle nested objects
        nested_props = prop_schema.get('properties', {})
        nested_required = prop_schema.get('required', [])
        nested_obj = {}
        for nested_prop_name in nested_required:
            if nested_prop_name in nested_props:
                nested_obj[nested_prop_name] = _get_mock_value_for_type(
                    nested_prop_name, 
                    nested_props[nested_prop_name], 
                    marketplace_id, 
                    language_tag
                )
        return nested_obj
    
    return "N/A"


def is_spreadsheet_field(field_name):
    """
    Check if a field is one of the fields we get from the spreadsheet.
    These fields should be validated strictly, not auto-filled.
    """
    # Direct match
    if field_name in SPREADSHEET_FIELDS:
        return True
    
    # Check for array fields that come from spreadsheet (like bullet_point, images)
    field_lower = field_name.lower()
    if any(spread_field in field_lower for spread_field in 
           ['bullet_point', 'image', 'product_description', 'item_name']):
        return True
    
    return False


def validate_payload(payload, product_schema, auto_fix=True, max_retries=50, marketplace_id="ATVPDKIKX0DER", language_tag="en_US"):
    """
    Validates payload against product schema.
    
    Strategy:
    1. Fields from spreadsheet (our 20 fields) are validated strictly
    2. Other required fields are automatically filled with appropriate mock data
    3. Only shows validation errors for spreadsheet fields that need manual fixing
    """
    attempts = 0
    attributes = payload.get("attributes", {})
    schema_properties = product_schema.get("properties", {})
    required_fields = product_schema.get("required", [])
    
    # Track which fields we auto-filled (for reporting)
    auto_filled_fields = []
    removed_fields = set()
    
    # Track re-attempt counts per field to avoid infinite loops on the same field
    field_retry_counts = {}
    
    # Track fields that turn out to be required dynamically (e.g. conditional requirements)
    dynamically_required_fields = set()
    
    while attempts < max_retries:
        attempts += 1
        try:
            validate(instance=attributes, schema=product_schema)
            print("✅ Payload is valid!")
            if auto_filled_fields:
                print(f"   📝 Auto-filled {len(auto_filled_fields)} non-spreadsheet required fields with mock data")
            if attempts > 1:
                print(f"   (after {attempts-1} auto-corrections)")
            return True
            
        except ValidationError as e:
            error_path = list(e.path)
            field_name = error_path[0] if error_path else None
            
            # Initialize retry count for this field
            if field_name:
                field_retry_counts[field_name] = field_retry_counts.get(field_name, 0) + 1
                # If we've tried to fix this field 3 times and it still fails, give up or try deletion
                if field_retry_counts[field_name] > 3 and field_name in required_fields:
                     print(f"⚠️  Failed to auto-fix required field '{field_name}' after 3 attempts")
                     # Fall through to error reporting
            
            # Check if this is a missing required field error
            if "'required property" in e.message or "is a required property" in e.message:
                match = re.search(r"'(\w+)' is a required property", e.message)
                if not match:
                     # Try finding the property name from the path or message context if regex fails
                     pass
                
                if match and auto_fix:
                    missing_field = match.group(1)
                    dynamically_required_fields.add(missing_field)
                    
                    # Check if we already tried to add this field and failed significantly
                    # allow one retry if it was removed, but check recursion
                    if missing_field in removed_fields:
                        print(f"⚠️  Required field '{missing_field}' was previously removed as invalid. Attempting to re-add with robust mock.")
                        if missing_field in schema_properties:
                             field_props = schema_properties[missing_field]
                             # Force regeneration
                             mock_value = get_mock_value_for_field(missing_field, field_props, schema_properties, marketplace_id, language_tag)
                             attributes[missing_field] = mock_value
                             # Remove from removed_fields so we don't loop forever if it fails again immediately, 
                             # but rely on retry_counts to stop infinite loops
                             removed_fields.remove(missing_field)
                             continue
                        else:
                             print(f"❌ Cannot auto-fix '{missing_field}': not in schema properties")
                             return False
                    
                    # Check if this is a spreadsheet field
                    if is_spreadsheet_field(missing_field):
                        # This is a field we should have from spreadsheet - show error
                        print(f"❌ Missing required spreadsheet field: '{missing_field}'")
                        print(f"   This field must be provided in your Google Spreadsheet")
                        print("   Error:", e.message)
                        return False
                    
                    # Not a spreadsheet field - auto-fill with mock data
                    if missing_field in schema_properties:
                        field_props = schema_properties[missing_field]
                        mock_value = get_mock_value_for_field(missing_field, field_props, schema_properties, marketplace_id, language_tag)
                        attributes[missing_field] = mock_value
                        auto_filled_fields.append(missing_field)
                        print(f"🔧 Auto-filled required field '{missing_field}' with mock data")
                        
                        # If we just added 'ghs', double check we didn't miss its dependencies inside get_mock
                        continue

            # Check for empty array or invalid content errors
            if "should be non-empty" in e.message or "does not contain items matching" in e.message or "is not valid" in e.message:
                if field_name:
                    # Check if this is a spreadsheet field
                    if is_spreadsheet_field(field_name):
                        # This is a field from spreadsheet
                        if field_name in required_fields:
                            # Required spreadsheet field with bad data - show error
                            print(f"❌ Required spreadsheet field '{field_name}' has invalid data")
                            print(f"   Please fix this in your Google Spreadsheet")
                            print("   Error:", e.message)
                            print("   Path:", error_path)
                            return False
                        else:
                            # Optional spreadsheet field with bad data - remove it
                            if field_name in attributes:
                                del attributes[field_name]
                                removed_fields.add(field_name)
                                print(f"🔧 Removed invalid optional spreadsheet field: '{field_name}'")
                                continue
                    else:
                        # Not a spreadsheet field - try to fix or remove
                        is_required = field_name in required_fields or field_name in dynamically_required_fields
                        
                        if is_required:
                            # Try to fix with better mock data
                            if field_name not in removed_fields or field_retry_counts.get(field_name, 0) < 2:
                                field_props = schema_properties.get(field_name, {})
                                mock_value = get_mock_value_for_field(field_name, field_props, schema_properties, marketplace_id, language_tag)
                                attributes[field_name] = mock_value
                                print(f"🔧 Retrying auto-fill for '{field_name}' with improved mock data")
                                continue
                            else:
                                print(f"⚠️  Cannot auto-fix required field '{field_name}'")
                                print("   Error:", e.message)
                                return False
                        else:
                            # Optional field - remove it
                            if field_name in attributes:
                                del attributes[field_name]
                                removed_fields.add(field_name)
                                print(f"🔧 Removed problematic optional field: '{field_name}' (Error: {e.message})")
                                continue
            
            # For any other validation error
            if field_name and not is_spreadsheet_field(field_name):
                # Error in a non-spreadsheet field
                is_required = field_name in required_fields or field_name in dynamically_required_fields
                
                if is_required:
                    # Try different mock data
                    if field_name not in removed_fields or field_retry_counts.get(field_name, 0) < 2:
                        field_props = schema_properties.get(field_name, {})
                        if field_props:
                            print(f"🔧 Attempting to fix required field '{field_name}'...")
                            # Remove it and let the required field logic re-add it OR overwrite
                            # If we just delete it, the next loop will see it missing and add it back (infinite loop potential)
                            # So better to overwrite it with a new mock value
                            mock_value = get_mock_value_for_field(field_name, field_props, schema_properties, marketplace_id, language_tag)
                            attributes[field_name] = mock_value
                            continue
                else:
                    # Remove optional field that's causing issues
                    if field_name in attributes:
                        del attributes[field_name]
                        removed_fields.add(field_name)
                        print(f"🔧 Removed problematic optional field: '{field_name}' (Error: {e.message})")
                        continue
            
            # Can't auto-fix or it's a spreadsheet field error
            print("❌ Validation error:")
            print("   ", e.message)
            print("   Path:", error_path)
            if field_name:
                print(f"   Field: '{field_name}'")
                if is_spreadsheet_field(field_name):
                    print("   ⚠️  This is a spreadsheet field - please fix in your data source")
            return False
    
    print(f"❌ Reached maximum attempts ({max_retries})")
    return False
