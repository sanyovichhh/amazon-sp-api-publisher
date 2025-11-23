# AmazonPoster

AmazonPoster is a Python-based automation tool designed to streamline the process of listing products on Amazon. It reads product data from a Google Sheet, identifies the correct Amazon Product Type, validates the data against Amazon's schemas, and submits product listings to Seller Central via the Amazon Selling Partner API (SP-API).

## Features

- **Google Sheets Integration**: Reads product data directly from a configured Google Sheet.
- **Smart Product Type Detection**: Automatically searches for and identifies the correct Amazon Product Type based on the product title.
- **Schema Validation**: Fetches the latest JSON schemas from Amazon and validates product payloads before submission to ensure data integrity.
- **SP-API Integration**: Handles authentication (LWA) and communicates with Amazon's Feeds API to create and submit listing feeds.
- **Status Monitoring**: Tracks the processing status of submitted feeds until completion.

## Project Structure

- `main.py`: The entry point of the application. Orchestrates the data fetching, validation, and submission flow.
- `src/auth/`: Handles Amazon OAuth2 authentication (Token Manager).
- `src/builders/`: Contains logic for building listing payloads and feeds.
- `src/config/`: Configuration settings and constants.
- `src/product_types/`: logic for finding product types, loading schemas, and validating data.
- `src/sheets/`: Module for reading data from Google Sheets.
- `src/spapi/`: Client for interacting with Amazon SP-API Feeds.
- `src/utils/`: Utility functions (e.g., title formatting).

## Prerequisites

- Python 3.x
- An Amazon Seller Central account.
- Registered SP-API credentials (LWA App ID, Client Secret, and Refresh Token).

## Installation

1.  **Clone the repository** (if applicable) or download the source code.

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  Create a `.env` file in the root directory of the project.
2.  Add the following environment variables with your credentials:

    ```env
    SHEET_ID=your_google_sheet_id_here
    LWA_APP_ID=your_lwa_app_id
    LWA_CLIENT_SECRET=your_lwa_client_secret
    REFRESH_TOKEN=your_spapi_refresh_token
    ```

### Google Sheets Setup
- The `SHEET_ID` is the long string of characters in your Google Sheet URL (e.g., `docs.google.com/spreadsheets/d/THIS_PART_IS_THE_ID/edit`).
- **Important**: Ensure your Google Sheet is accessible. The application downloads it as a CSV. You may need to set the sharing settings to "Anyone with the link" or ensure the environment has access to the URL.

## Usage

To run the application, execute the `main.py` script:

```bash
python main.py
```

### Workflow
1.  The script reads the product list from the Google Sheet.
2.  For each product:
    - It identifies the Amazon Product Type.
    - It validates the product data against the Amazon schema.
    - It creates a JSON listing payload.
    - It submits the payload as a Feed to Amazon.
3.  The script monitors the feed status and outputs the final result (DONE, CANCELLED, or FATAL).

