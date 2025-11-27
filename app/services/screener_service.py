import concurrent.futures
from dividends.screener.core import screen_stock
from dividends.data.spreadsheet import get_tickers_from_spreadsheet
from dividends.data.yahoo import get_sp500_yield
from config import Config

def get_available_categories():
    """Returns available stock categories"""
    return {
        'champions': 'Champions (25+ years)',
        'contenders': 'Contenders (10-24 years)',
        'challengers': 'Challengers (5-9 years)',
        'all': 'All dividend growth stocks'
    }

def get_tickers_from_category(category):
    """Get tickers from a specific category"""
    if category not in get_available_categories().keys():
        return []
        
    return get_tickers_from_spreadsheet(category)

def screen_tickers(tickers):
    """
    Screen multiple tickers concurrently
    
    Args:
        tickers (list): List of ticker symbols
        
    Returns:
        dict: Results with stats and screened stocks data
    """
    if not tickers:
        return {
            "status": "error",
            "message": "No tickers provided"
        }
    
    # Fetch S&P 500 yield once for all stocks
    sp500_yield = get_sp500_yield()
    
    # Determine the number of workers
    max_workers = min(Config.MAX_WORKERS, len(tickers))
    
    # Process stocks concurrently
    screened_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks and map them to their tickers
        future_to_ticker = {executor.submit(screen_stock, ticker, sp500_yield): ticker for ticker in tickers}
        
        # Process results as they complete
        for future in concurrent.futures.as_completed(future_to_ticker):
            ticker = future_to_ticker[future]
            
            try:
                result = future.result()
                screened_results.append(result)
            except Exception as e:
                # Handle any unhandled exceptions from the worker thread
                screened_results.append({
                    "ticker": ticker,
                    "company": "Unknown (Error)",
                    "status": "Error",
                    "reasons": [f"Error: {str(e)}"]
                })
    
    # Sort results: Pass, Warning, Fail, Error
    def sort_key(result):
        status = result["status"]
        if status == "Pass Initial Screen":
            return 0
        elif status == "Warning":
            return 1
        elif status == "Fail":
            return 2
        else:  # Error
            return 3
            
    sorted_results = sorted(screened_results, key=sort_key)
    
    # Get summary statistics
    status_counts = {}
    passing_tickers = []
    
    for result in screened_results:
        status = result["status"]
        status_counts[status] = status_counts.get(status, 0) + 1
        
        if status == "Pass Initial Screen":
            ticker = result["ticker"]
            company = result.get("company", "Unknown")
            passing_tickers.append({"ticker": ticker, "company": company})
    
    # Prepare the final response
    response = {
        "summary": {
            "total": len(screened_results),
            "status_counts": status_counts,
            "passing_tickers": passing_tickers,
            "sp500_yield": sp500_yield
        },
        "results": sorted_results
    }
    
    return response