from src.config.constants import MARKETPLACE_ID_US

def get_mock_value_for_field(field_name, field_props, schema_properties, marketplace_id=MARKETPLACE_ID_US, language_tag="en_US"):
    """
    Generate appropriate mock data for a field based on its schema properties.
    Handles complex nested structures, selectors, and required fields.
    """
    field_type = field_props.get('type', None)
    
    if 'enum' in field_props:
        enum_values = field_props['enum']
        if enum_values:
            safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
            for val in enum_values:
                if str(val).lower() in safe_terms:
                    return val
            return enum_values[0]
            
    if 'oneOf' in field_props or 'anyOf' in field_props:
        schemas = field_props.get('oneOf', field_props.get('anyOf', []))
        if schemas:
            for schema in schemas:
                if schema.get('type') in ['string', 'object', 'array', 'boolean', 'number', 'integer']:
                    return get_mock_value_for_field(field_name, schema, schema_properties, marketplace_id, language_tag)
            return get_mock_value_for_field(field_name, schemas[0], schema_properties, marketplace_id, language_tag)
    
    field_lower = field_name.lower()
    
    if field_type == "array":
        items_schema = field_props.get('items', {})
        min_items = field_props.get('minItems', 0)
        
        # Special handling for GHS
        if 'ghs' in field_lower:
            count = max(1, min_items)
            if 'enum' in items_schema:
                 return [items_schema['enum'][0]] * count
            
            if items_schema.get('type') == 'object':
                obj = {}
                item_props = items_schema.get('properties', {})
                for prop_name, prop_schema in item_props.items():
                    if 'enum' in prop_schema:
                        obj[prop_name] = prop_schema['enum'][0]
                    elif prop_schema.get('type') == 'string':
                         obj[prop_name] = "not_applicable"
                for prop_name in items_schema.get('required', []):
                     if prop_name not in obj:
                          obj[prop_name] = _get_mock_value_for_type(prop_name, item_props.get(prop_name, {}), marketplace_id, language_tag)
                return [obj] * count
            
            if items_schema.get('type') == 'string':
                 return ["not_applicable"] * count

        if 'enum' in items_schema and min_items > 0:
            return [items_schema['enum'][0]] * min_items
        
        if 'oneOf' in items_schema or 'anyOf' in items_schema:
            schemas = items_schema.get('oneOf', items_schema.get('anyOf', []))
            if schemas and min_items > 0:
                first_schema = schemas[0]
                if first_schema.get('type') == 'object':
                    obj = {}
                    for prop_name, prop_schema in first_schema.get('properties', {}).items():
                        if prop_name in first_schema.get('required', []):
                            if prop_schema.get('type') == 'string':
                                obj[prop_name] = prop_schema['enum'][0] if 'enum' in prop_schema else "N/A"
                            elif prop_schema.get('type') == 'number':
                                obj[prop_name] = 1.0
                    return [obj] * min_items
        
        item_type = items_schema.get('type', None)
        if min_items > 0:
            if item_type == "object":
                obj = {}
                item_props = items_schema.get('properties', {})
                item_required = items_schema.get('required', [])
                
                selectors = field_props.get('selectors', [])
                if 'marketplace_id' in selectors or 'marketplace_id' in item_required:
                    obj['marketplace_id'] = marketplace_id
                if 'language_tag' in selectors or 'language_tag' in item_required:
                    obj['language_tag'] = language_tag
                
                for prop_name in item_required:
                    if prop_name not in obj:
                        prop_schema = item_props.get(prop_name, {})
                        obj[prop_name] = _get_mock_value_for_type(prop_name, prop_schema, marketplace_id, language_tag)
                
                if not obj: obj = {"value": "N/A"}
                return [obj] * min_items
            
            elif item_type == "string":
                return ["N/A"] * min_items
            else:
                return ["N/A"] * min_items
        
        return []
    
    return _get_mock_value_for_type(field_name, field_props, marketplace_id, language_tag)


def _get_mock_value_for_type(prop_name, prop_schema, marketplace_id=MARKETPLACE_ID_US, language_tag="en_US"):
    prop_type = prop_schema.get('type', 'string')
    prop_name_lower = prop_name.lower()
    
    if '$ref' in prop_schema:
        ref = prop_schema['$ref']
        if 'marketplace_id' in ref: return marketplace_id
        elif 'language_tag' in ref: return language_tag
    
    if prop_type == 'string':
        if 'enum' in prop_schema:
            safe_terms = ['not_applicable', 'none', 'no', 'n/a', 'not applicable', 'unknown']
            for val in prop_schema['enum']:
                if str(val).lower() in safe_terms: return val
            return prop_schema['enum'][0]
        
        defaults = {
            'marketplace_id': marketplace_id,
            'language_tag': language_tag,
            'currency': "USD",
            'value': "N/A",
            'brand': "Generic",
            'item_type_keyword': "generic-item",
            'country_of_origin': "US",
            'supplier_declared_dg_hz_regulation': "not_applicable"
        }
        
        for key, val in defaults.items():
            if key in prop_name_lower: return val
            
        if 'format' in prop_schema and prop_schema['format'] in ['date', 'date-time']:
            return "2025-01-01"
            
        return "N/A"
        
    elif prop_type == 'number':
        return max(prop_schema.get('minimum', 0), 1.0)
    elif prop_type == 'integer':
        return max(prop_schema.get('minimum', 0), 1)
    elif prop_type == 'boolean':
        return prop_schema['enum'][0] if 'enum' in prop_schema else False
        
    elif prop_type == 'array':
        items_schema = prop_schema.get('items', {})
        min_items = prop_schema.get('minItems', 0)
        if min_items > 0:
            if 'enum' in items_schema: return [items_schema['enum'][0]] * min_items
            if items_schema.get('type') == 'string': return ["N/A"] * min_items
        return []

    elif prop_type == 'object':
        nested_props = prop_schema.get('properties', {})
        nested_required = prop_schema.get('required', [])
        nested_obj = {}
        for p in nested_required:
            if p in nested_props:
                nested_obj[p] = _get_mock_value_for_type(p, nested_props[p], marketplace_id, language_tag)
        return nested_obj
    
    return "N/A"
