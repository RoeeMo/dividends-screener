import concurrent.futures
import argparse
from dividends.utils.logger import DividendLogger
import dividends.utils.logger as logger_module
from dividends.data.spreadsheet import get_tickers_from_spreadsheet
from dividends.screener.core import screen_stock
from dividends.data.yahoo import get_sp500_yield

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Screen dividend stocks against quality and valuation criteria',
        epilog='If no options are provided, will screen the default ticker AFL'
    )
    
    # Create a group for ticker source options (all optional)
    source_group = parser.add_mutually_exclusive_group()
    
    # Option 1: Manual ticker entry (made optional)
    source_group.add_argument(
        '--tickers', '-t',
        nargs='+',
        help='One or more stock ticker symbols to screen (e.g. -t AAPL MSFT JNJ)',
        metavar='TICKER'
    )
    
    # Option 2: Use spreadsheet data
    source_group.add_argument(
        '--use-spreadsheet', '-s',
        choices=['champions', 'contenders', 'challengers', 'all'],
        help='Use tickers from the spreadsheet instead of manual input'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Display detailed screening process and debug information'
    )
    
    parser.add_argument(
        '--limit', '-l',
        type=int,
        help='Limit the number of stocks to process (useful when screening many stocks)'
    )
    
    args = parser.parse_args()
    
    # Initialize the global logger
    logger_module.logger = DividendLogger(verbose=args.verbose)
    
    # Set default tickers
    default_tickers = ["AFL"]
    
    # Only show full header in verbose mode or normal run
    print("\n" + "="*50)
    print(" DIVIDEND STOCK SCREENER ".center(50, "="))
    print("="*50)

    # Determine which tickers to screen
    if args.use_spreadsheet:
        tickers_to_screen = get_tickers_from_spreadsheet(args.use_spreadsheet)
        if not tickers_to_screen:
            print(f"No tickers found in the spreadsheet category: {args.use_spreadsheet}")
            return
        
        category_map = {
            'champions': 'Champions (25+ years)',
            'contenders': 'Contenders (10-24 years)',
            'challengers': 'Challengers (5-9 years)',
            'all': 'All dividend growth stocks'
        }
        
        print(f"Screening {len(tickers_to_screen)} stocks from {category_map[args.use_spreadsheet]}")
        
        # Apply limit if specified
        if args.limit and args.limit > 0 and args.limit < len(tickers_to_screen):
            print(f"Limiting to first {args.limit} stocks")
            tickers_to_screen = tickers_to_screen[:args.limit]
    
    elif args.tickers:
        # Convert to list of uppercase tickers
        tickers_to_screen = [ticker.upper() for ticker in args.tickers]
    else:
        tickers_to_screen = default_tickers
        print(f"Using default tickers: {', '.join(tickers_to_screen)}")
    
    logger_module.logger.info("\nStarting Stock Screening (Using Real Data)...")
    logger_module.logger.info("="*50)
    
    if not args.verbose:
        print(f"Processing {len(tickers_to_screen)} stock(s)... Please wait.\n")

    # Fetch S&P 500 yield once, before processing any stocks
    print("Fetching S&P 500 yield data...")
    sp500_yield = get_sp500_yield()
    print(f"S&P 500 yield: {sp500_yield:.2f}%\n")

    # Determine the number of workers based on the number of tickers
    max_workers = min(10, len(tickers_to_screen))  # Cap at 10 workers to avoid API rate limits
    
    # Process stocks concurrently
    screened_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks and map them to their tickers
        future_to_ticker = {executor.submit(screen_stock, ticker, sp500_yield): ticker for ticker in tickers_to_screen}
        
        # Process results as they complete
        completed = 0
        for future in concurrent.futures.as_completed(future_to_ticker):
            completed += 1
            ticker = future_to_ticker[future]
            
            # Show progress
            if len(tickers_to_screen) > 10 and not args.verbose:
                print(f"Progress: {completed}/{len(tickers_to_screen)} stocks processed", end="\r", flush=True)
            
            try:
                result = future.result()
                screened_results.append(result)
                
                # Only show individual results in verbose mode
                if args.verbose:
                    print(f"\nProcessed {ticker}:")
                    print("-" * 50)
            except Exception as e:
                # Handle any unhandled exceptions from the worker thread
                print(f"\nError processing {ticker}: {e}")
                # Add an error result so this stock still appears in the summary
                screened_results.append({
                    "ticker": ticker,
                    "company": "Unknown (Thread Error)",
                    "status": "Error",
                    "reasons": [f"Threading error: {str(e)}"]
                })
    
    # Ensure we end with a newline after progress updates
    if len(tickers_to_screen) > 10 and not args.verbose:
        print()

    # Stop here if there are no results
    if not screened_results:
        print("No stocks were processed. Exiting.")
        return

    print("\n" + "="*50)
    print(" SCREENING RESULTS SUMMARY ".center(50, "="))
    print("="*50)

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

    # For large result sets, show a summary first
    if len(sorted_results) > 10:
        status_counts = {}
        for result in screened_results:
            status = result["status"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print("Overview:")
        for status, count in status_counts.items():
            print(f"  {status}: {count} stocks")
        print("\nShowing detailed results...\n")

    # Show full results for each stock
    for result in sorted_results:
        ticker = result['ticker']
        company = result.get('company', 'Unknown')
        
        # Format the header with ticker, company name, and status
        status_emoji = "✅" if result['status'] == "Pass Initial Screen" else "⚠️" if result['status'] == "Warning" else "❌"
        header = f"{ticker} ({company}): {status_emoji} {result['status']}"
        print(f"\n{header}")
        print("-" * len(header))
        
        # Display key metrics if available
        print("Key Metrics:")
        price = result.get('price', 0)
        div_yield = result.get('yield', 0)
        div_years = result.get('consecutive_years', 'N/A')
        dgr_5y = result.get('dgr_5y', 'N/A')
        chowder = result.get('chowder_number', 'N/A')
        
        print(f"  Price: ${price:.2f}, Yield: {div_yield:.2f}%, Dividend History: {div_years} years")
        
        # Fix the formatting to properly handle None values
        dgr_str = 'N/A' if dgr_5y is None or dgr_5y == 'N/A' else f"{dgr_5y:.2f}%"
        chowder_str = 'N/A' if chowder is None or chowder == 'N/A' else f"{chowder:.2f}"
        print(f"  5Y DGR: {dgr_str}, Chowder Number: {chowder_str}")
        
        # Display reasons for failure or warning
        if result.get('reasons'):
            print("\nReasons:")
            for reason in result['reasons']:
                print(f"  • {reason}")
        
        # Display required manual checks
        if result.get('manual_checks'):
            print("\nManual Checks Required:")
            # Print unique manual checks
            unique_checks = sorted(list(set([check.split(':')[1].strip() if ':' in check else check for check in result['manual_checks']])))
            for check_desc in unique_checks:
                 print(f"  • {check_desc}")
        
        # Display notes
        if result.get('notes'):
             print("\nNotes:")
             for note in result['notes']:
                  print(f"  • {note}")

    print("\n" + "="*50)
    
        # Count results by status
    status_counts = {}
    passing_tickers = []  # New list to track passing tickers
    
    for result in screened_results:
        status = result["status"]
        status_counts[status] = status_counts.get(status, 0) + 1
        
        # Add tickers that passed to our list
        if status == "Pass Initial Screen":
            ticker = result["ticker"]
            company = result.get("company", "Unknown").replace(", Inc.", "").replace(" Corporation", "")
            passing_tickers.append(f"{ticker} ({company})")
    
    print("Summary:")
    for status, count in status_counts.items():
        print(f"  {status}: {count} stocks")
    
    # Print the list of passing tickers if any exists
    if passing_tickers:
        print("\nStocks Passing Initial Screen:")
        # Format in columns if there are many passing stocks
        if len(passing_tickers) > 6:
            # Organize into multiple columns
            col_width = max(len(ticker) for ticker in passing_tickers) + 2  # +2 for spacing
            num_cols = min(3, len(passing_tickers))  # Cap at 3 columns
            num_rows = (len(passing_tickers) + num_cols - 1) // num_cols  # Ceiling division
            
            # Print row by row
            for row in range(num_rows):
                row_items = []
                for col in range(num_cols):
                    idx = row + col * num_rows
                    if idx < len(passing_tickers):
                        row_items.append(passing_tickers[idx].ljust(col_width))
                print("  " + "".join(row_items))
        else:
            # Simple list for few passing stocks
            for ticker in passing_tickers:
                print(f"  • {ticker}")
    
    print("="*50)
    print("Screening complete!")

if __name__ == "__main__":
    main()