import pandas as pd
from src.config.constants import GOOGLE_SHEETS_EXPORT_URL_TEMPLATE


def get_products(sheet_id):
    url = GOOGLE_SHEETS_EXPORT_URL_TEMPLATE.format(sheet_id=sheet_id)
    data = pd.read_csv(url)
    return data.to_dict(orient="records")
