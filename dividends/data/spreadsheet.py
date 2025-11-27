import os
import pandas as pd
from datetime import datetime
from dividends.utils.logger import logger

# Global variable to store the data (loaded once)
DIVIDEND_DATA = None

def load_dividend_data():
    """
    Loads the dividend champions spreadsheet data into DataFrames.
    Returns a dictionary of DataFrames for Champions, Contenders, and Challengers.
    """
    # Allow customization via environment variable, default to stocks-2025-11-27.csv
    file_path = os.environ.get('SPREADSHEET_PATH', 'stocks-2025-11-27.csv')

    # Check if file exists
    if not os.path.exists(file_path):
        logger.error(f"ERROR: Required file '{file_path}' not found!")
        logger.error(f"Save it as '{file_path}' in the project root directory:")
        logger.error(f"  {os.path.abspath(os.getcwd())}")
        return {}

    try:
        # Load the CSV file
        df = pd.read_csv(file_path)

        # Convert percentage columns from strings (e.g., "4.0%") to floats
        percentage_columns = ['Div Yield', '5Y Avg Yield', 'DGR 1Y', 'DGR 3Y', 'DGR 5Y',
                             'DGR 10Y', 'TTR 1Y', 'TTR 3Y', 'NPM', 'ROE', 'Revenue 1Y', 'EPS 1Y']
        for col in percentage_columns:
            if col in df.columns:
                # Remove '%' and convert to float, handling NaN values
                df[col] = df[col].astype(str).str.replace('%', '').replace('nan', pd.NA)
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # Convert currency columns from strings (e.g., "$1.50") to floats
        currency_columns = ['Price', 'Current Div', 'Annualized', 'Previous Div', 'Low', 'High',
                           'FV (Peter Lynch)', 'CF/Share']
        for col in currency_columns:
            if col in df.columns:
                # Remove '$' and ',' and convert to float, handling NaN values
                df[col] = df[col].astype(str).str.replace('$', '').str.replace(',', '').replace('nan', pd.NA)
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # Filter data by Stock Type column
        champions_df = df[df['Stock Type'] == 'Champion'].copy()
        contenders_df = df[df['Stock Type'] == 'Contender'].copy()
        challengers_df = df[df['Stock Type'] == 'Challenger'].copy()
        kings_df = df[df['Stock Type'] == 'King'].copy()

        # Store the DataFrames in a dictionary
        # Note: Kings are typically elite dividend stocks, often treated similarly to Champions
        data = {
            'Champions': champions_df,
            'Contenders': contenders_df,
            'Challengers': challengers_df,
            'Kings': kings_df
        }

        # Get file timestamp for reference
        file_timestamp = datetime.fromtimestamp(os.path.getmtime(file_path))
        file_date_str = file_timestamp.strftime("%Y-%m-%d")

        # Print debugging info - number of companies in each category
        logger.info(f"Loaded dividend data from '{file_path}' (last updated: {file_date_str})")
        logger.info(f"Champions: {len(champions_df)} companies (25+ years)")
        logger.info(f"Contenders: {len(contenders_df)} companies (10-24 years)")
        logger.info(f"Challengers: {len(challengers_df)} companies (5-9 years)")
        logger.info(f"Kings: {len(kings_df)} companies (elite dividend stocks)")

        return data

    except Exception as e:
        logger.error(f"Error loading dividend data: {e}")
        return {}

def check_dividend_increase_history(ticker):
    """
    Checks if the stock has >= 5 years of consecutive dividend increases.
    Uses the Champions, Contenders, and Challengers spreadsheet data.
    Returns: True (meets criteria), False (does not meet), or 'Data Missing'.
    """
    global DIVIDEND_DATA
    
    logger.info(f"--- Checking dividend increase history for {ticker} ---")
    
    # Load the data if not already loaded
    if DIVIDEND_DATA is None:
        DIVIDEND_DATA = load_dividend_data()
        
    if not DIVIDEND_DATA:
        logger.info(f"--- Result for {ticker}: Data Missing (spreadsheet couldn't be loaded) ---")
        return 'Data Missing', None
    
    # Look for the ticker in each sheet
    for sheet_name, df in DIVIDEND_DATA.items():
        # Make sure Symbol column exists
        if 'Symbol' not in df.columns:
            continue
            
        # Find rows matching the ticker
        ticker_rows = df[df['Symbol'] == ticker]
        
        if not ticker_rows.empty:
            # Stock found in this sheet
            # Champions have 25+ years, Contenders 10-24 years, Challengers 5-9 years, Kings are special
            # Map stock type to approximate years if 'No Years' column is not available
            if 'No Years' in df.columns:
                years = ticker_rows['No Years'].values[0]
            else:
                # Estimate based on stock type
                stock_type_years = {
                    'Champion': 25,
                    'Contender': 15,
                    'Challenger': 7,
                    'King': 25  # Kings are similar to Champions
                }
                stock_type = ticker_rows['Stock Type'].values[0] if 'Stock Type' in df.columns else None
                years = stock_type_years.get(stock_type, None)

            if years is not None and not pd.isna(years):
                consecutive_years = int(years)
                result = consecutive_years >= 5  # Consider stocks with 5+ years of increases
                logger.info(f"--- Result for {ticker}: {result} ({consecutive_years} consecutive years of increases) ---")
                return result, consecutive_years  # Return both result and the actual number of years
    
    # If we get here, the stock was not found in any sheet
    logger.info(f"--- Result for {ticker}: Data Missing (not found in spreadsheet) ---")
    return 'Data Missing', None

def get_5y_dgr(ticker):
    """
    Gets the 5-Year Average Dividend Growth Rate from the spreadsheet.
    Returns: The growth rate (float) or None if missing/invalid.
    """
    global DIVIDEND_DATA
    
    logger.info(f"--- Getting 5Y DGR for {ticker} ---")
    
    # Load the data if not already loaded
    if DIVIDEND_DATA is None:
        DIVIDEND_DATA = load_dividend_data()
        
    if not DIVIDEND_DATA:
        logger.info(f"--- 5Y DGR for {ticker}: Data Missing (spreadsheet couldn't be loaded) ---")
        return None
    
    # Look for the ticker in each sheet
    for sheet_name, df in DIVIDEND_DATA.items():
        # Make sure Symbol column exists
        if 'Symbol' not in df.columns:
            continue
            
        # Find rows matching the ticker
        ticker_rows = df[df['Symbol'] == ticker]
        
        if not ticker_rows.empty:
            # Stock found in this sheet
            dgr_5y = ticker_rows['DGR 5Y'].values[0] if 'DGR 5Y' in df.columns else None
            
            if dgr_5y is not None and not pd.isna(dgr_5y):
                dgr_value = float(dgr_5y)
                logger.info(f"--- 5Y DGR for {ticker}: {dgr_value:.2f}% ---")
                return dgr_value
    
    # If we get here, the stock was not found in any sheet or has no DGR data
    logger.info(f"--- 5Y DGR for {ticker}: Data Missing (not found in spreadsheet) ---")
    return None

def get_dividend_info(ticker):
    """
    Gets comprehensive dividend information from the spreadsheet.
    Returns a dictionary with all available dividend metrics.
    """
    global DIVIDEND_DATA
    
    # Load the data if not already loaded
    if DIVIDEND_DATA is None:
        DIVIDEND_DATA = load_dividend_data()
        
    if not DIVIDEND_DATA:
        return {"found": False, "error": "Spreadsheet couldn't be loaded"}
    
    # Look for the ticker in each sheet
    for sheet_name, df in DIVIDEND_DATA.items():
        # Make sure Symbol column exists
        if 'Symbol' not in df.columns:
            continue
            
        # Find rows matching the ticker
        ticker_rows = df[df['Symbol'] == ticker]
        
        if not ticker_rows.empty:
            # Stock found in this sheet
            row = ticker_rows.iloc[0]

            # Handle "No Years" column - may not exist in CSV, estimate from Stock Type
            if 'No Years' in row and not pd.isna(row['No Years']):
                consecutive_years = int(row['No Years'])
            elif 'Stock Type' in row and not pd.isna(row['Stock Type']):
                # Estimate based on stock type
                stock_type_years = {
                    'Champion': 25,
                    'Contender': 15,
                    'Challenger': 7,
                    'King': 25
                }
                consecutive_years = stock_type_years.get(row['Stock Type'], None)
            else:
                consecutive_years = None

            # Handle "Payouts/Year" column - CSV has no space, Excel might have space
            payouts_col = None
            if 'Payouts/Year' in row and not pd.isna(row['Payouts/Year']):
                payouts_col = 'Payouts/Year'
            elif 'Payouts/ Year' in row and not pd.isna(row['Payouts/ Year']):
                payouts_col = 'Payouts/ Year'

            # Extract all relevant dividend information
            info = {
                "found": True,
                "sheet": sheet_name,
                "consecutive_years": consecutive_years,
                "dgr_1y": float(row['DGR 1Y']) if 'DGR 1Y' in row and not pd.isna(row['DGR 1Y']) else None,
                "dgr_3y": float(row['DGR 3Y']) if 'DGR 3Y' in row and not pd.isna(row['DGR 3Y']) else None,
                "dgr_5y": float(row['DGR 5Y']) if 'DGR 5Y' in row and not pd.isna(row['DGR 5Y']) else None,
                "dgr_10y": float(row['DGR 10Y']) if 'DGR 10Y' in row and not pd.isna(row['DGR 10Y']) else None,
                "5y_avg_yield": float(row['5Y Avg Yield']) if '5Y Avg Yield' in row and not pd.isna(row['5Y Avg Yield']) else None,
                "current_div": float(row['Current Div']) if 'Current Div' in row and not pd.isna(row['Current Div']) else None,
                "payouts_per_year": int(row[payouts_col]) if payouts_col else None
            }
            return info
    
    # Stock not found in any sheet
    return {"found": False, "error": "Stock not found in spreadsheet"}

def get_tickers_from_spreadsheet(sheet_category='all'):
    """
    Get all tickers from the specified category in the dividend spreadsheet.

    Args:
        sheet_category (str): One of 'champions', 'contenders', 'challengers', 'kings', or 'all'

    Returns:
        list: List of ticker symbols
    """
    global DIVIDEND_DATA

    # Load the data if not already loaded
    if DIVIDEND_DATA is None:
        DIVIDEND_DATA = load_dividend_data()

    if not DIVIDEND_DATA:
        logger.error("Could not load spreadsheet data to extract tickers")
        return []

    tickers = []

    # Determine which sheets to process
    if sheet_category.lower() == 'all':
        sheets_to_process = ['Champions', 'Contenders', 'Challengers', 'Kings']
    elif sheet_category.lower() == 'champions':
        sheets_to_process = ['Champions']
    elif sheet_category.lower() == 'contenders':
        sheets_to_process = ['Contenders']
    elif sheet_category.lower() == 'challengers':
        sheets_to_process = ['Challengers']
    elif sheet_category.lower() == 'kings':
        sheets_to_process = ['Kings']
    else:
        logger.error(f"Invalid sheet category: {sheet_category}")
        return []

    # Extract tickers from each specified sheet
    for sheet_name in sheets_to_process:
        if sheet_name not in DIVIDEND_DATA:
            logger.warning(f"Sheet '{sheet_name}' not found in spreadsheet")
            continue

        df = DIVIDEND_DATA[sheet_name]

        # Make sure Symbol column exists
        if 'Symbol' not in df.columns:
            logger.warning(f"'Symbol' column not found in '{sheet_name}' sheet")
            continue

        # Add unique tickers to our list
        sheet_tickers = df['Symbol'].dropna().unique().tolist()
        tickers.extend(sheet_tickers)

    # Remove any duplicates (though there shouldn't be any)
    unique_tickers = list(set(tickers))

    logger.info(f"Extracted {len(unique_tickers)} tickers from {', '.join(sheets_to_process)} sheets")
    return unique_tickers