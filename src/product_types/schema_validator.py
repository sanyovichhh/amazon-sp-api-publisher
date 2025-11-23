from jsonschema import validate, ValidationError
import re
from src.config.constants import MARKETPLACE_ID_US
from src.product_types.mock_generator import get_mock_value_for_field
from src.product_types.validator_utils import is_spreadsheet_field

def validate_payload(payload, product_schema, auto_fix=True, max_retries=50, marketplace_id=MARKETPLACE_ID_US, language_tag="en_US"):
    """
    Validates payload against product schema.
    """
    attempts = 0
    attributes = payload.get("attributes", {})
    schema_properties = product_schema.get("properties", {})
    required_fields = product_schema.get("required", [])
    
    removed_fields = set()
    field_retry_counts = {}
    
    while attempts < max_retries:
        attempts += 1
        try:
            validate(instance=attributes, schema=product_schema)
            print("Payload is valid!")
            return True
            
        except ValidationError as e:
            if not _handle_validation_error(e, attributes, schema_properties, required_fields, 
                                          removed_fields, field_retry_counts, 
                                          auto_fix, marketplace_id, language_tag):
                return False
    
    print(f"Reached maximum attempts ({max_retries})")
    return False

def _handle_validation_error(e, attributes, schema_properties, required_fields, 
                           removed_fields, field_retry_counts, 
                           auto_fix, marketplace_id, language_tag):
    
    """
    Handle validation error.
    """
    error_path = list(e.path)
    field_name = error_path[0] if error_path else None
    
    if field_name:
        field_retry_counts[field_name] = field_retry_counts.get(field_name, 0) + 1
        if field_retry_counts[field_name] > 3 and field_name in required_fields:
             print(f"Failed to auto-fix required field '{field_name}' after 3 attempts")

    if "'required property" in e.message or "is a required property" in e.message:
        match = re.search(r"'(\w+)' is a required property", e.message)
        if match and auto_fix:
            missing_field = match.group(1)
            
            if missing_field in removed_fields and missing_field not in schema_properties:
                return False

            if is_spreadsheet_field(missing_field):
                print(f"Missing required spreadsheet field: '{missing_field}'")
                print("   Error:", e.message)
                return False
            
            if missing_field in schema_properties:
                attributes[missing_field] = get_mock_value_for_field(
                    missing_field, schema_properties[missing_field], schema_properties, marketplace_id, language_tag
                )
                if missing_field in removed_fields: removed_fields.remove(missing_field)
                return True

    if any(x in e.message for x in ["should be non-empty", "does not contain items matching", "is not valid"]):
        if field_name:
            if is_spreadsheet_field(field_name):
                if field_name in required_fields:
                    print(f"Required spreadsheet field '{field_name}' has invalid data")
                    print("   Error:", e.message)
                    return False
                else:
                    if field_name in attributes:
                        del attributes[field_name]
                        removed_fields.add(field_name)
                        return True
            else:
                is_required = field_name in required_fields
                if is_required and field_retry_counts.get(field_name, 0) < 2:
                    attributes[field_name] = get_mock_value_for_field(
                        field_name, schema_properties.get(field_name, {}), schema_properties, marketplace_id, language_tag
                    )
                    return True
                elif not is_required:
                    if field_name in attributes:
                        del attributes[field_name]
                        removed_fields.add(field_name)
                        return True

    if field_name and not is_spreadsheet_field(field_name):
        is_required = field_name in required_fields
        if is_required and field_retry_counts.get(field_name, 0) < 2:
             if field_name in schema_properties:
                attributes[field_name] = get_mock_value_for_field(
                    field_name, schema_properties[field_name], schema_properties, marketplace_id, language_tag
                )
                return True
        elif not is_required:
             if field_name in attributes:
                del attributes[field_name]
                removed_fields.add(field_name)
                return True

    print("Validation error:")
    print("   ", e.message)
    print("   Path:", error_path)
    if field_name:
        print(f"   Field: '{field_name}'")
        if is_spreadsheet_field(field_name):
            print("   This is a spreadsheet field - please fix in your data source")
    return False
