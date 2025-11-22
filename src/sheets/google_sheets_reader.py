import pandas as pd


def get_products(sheet_id):
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    data = pd.read_csv(url)
    return data.to_dict(orient="records")
