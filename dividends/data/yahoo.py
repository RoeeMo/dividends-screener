import yfinance as yf
from dividends.utils.logger import logger

def fetch_stock_data(ticker):
    """
    Fetches basic stock data from Yahoo Finance.
    Returns a dictionary of relevant stock metrics for dividend screening.
    """
    logger.info(f"--- Fetching data for {ticker} ---")
    
    try:
        # Get stock information
        stock = yf.Ticker(ticker)
        
        # Try to access basic info - this is where the 404 often happens
        try:
            info = stock.info
            if not info or len(info) < 3:  # Sometimes returns empty dict or minimal data
                raise ValueError(f"Insufficient data returned for {ticker}")
        except Exception as info_error:
            logger.warning(f"Could not fetch info for {ticker}: {info_error}")
            # Try alternative ticker formats if it's a special case
            alt_tickers = []
            
            # Handle special cases like WSO.B
            if '.' in ticker:
                # Try without the suffix
                base_ticker = ticker.split('.')[0]
                alt_tickers.append(base_ticker)
                # Try with a hyphen instead of period
                alt_tickers.append(ticker.replace('.', '-'))
            
            # For Canadian stocks sometimes need to add .TO suffix
            if not alt_tickers:
                alt_tickers.append(f"{ticker}.TO")
            
            # Try alternative tickers
            for alt_ticker in alt_tickers:
                logger.info(f"Trying alternative ticker: {alt_ticker}")
                try:
                    alt_stock = yf.Ticker(alt_ticker)
                    info = alt_stock.info
                    if info and len(info) > 2:
                        logger.info(f"✅ Successfully used alternative ticker {alt_ticker} for {ticker}")
                        break
                except Exception as alt_error:
                    logger.info(f"❌ Alternative {alt_ticker} failed: {alt_error}")
            else:  # No alternative worked
                raise ValueError(f"Could not find valid ticker for {ticker}")
        
        # Calculate dividend yield properly
        raw_yield = info.get('dividendYield', 0)
        
        # Normalize the yield value
        if raw_yield > 0:
            dividend_yield = round(raw_yield, 2)
        else:
            dividend_yield = 0.0
        
        stock_data = {
            "ticker": ticker,
            "company": info.get('shortName', 'Unknown'),
            "price": info.get('currentPrice', info.get('regularMarketPrice', 0)),
            "pays_dividend": info.get('dividendRate', 0) > 0,
            "dividend_yield": dividend_yield,
            "dividend_per_share": info.get('dividendRate', 0),
            "ttm_eps": info.get('trailingEPS', None),
            "debt_to_equity": info.get('debtToEquity', None) / 100 if info.get('debtToEquity') else None,
            "roe": info.get('returnOnEquity', None) * 100 if info.get('returnOnEquity') else None,
            "market_cap": info.get('marketCap', 0),
            "beta": info.get('beta', None)
        }
        
        # Ensure consistency if pays_dividend is False
        if not stock_data["pays_dividend"]:
            stock_data["dividend_yield"] = 0.0
            stock_data["dividend_per_share"] = 0.0
            
        logger.info(f"--- Data for {ticker}: {stock_data} ---")
        return stock_data
        
    except Exception as e:
        logger.error(f"Error fetching data for {ticker}: {e}")
        # Return default values with warning flag
        return {
            "ticker": ticker,
            "company": "Unknown (Error)",
            "price": 0,
            "pays_dividend": False,
            "dividend_yield": 0.0,
            "dividend_per_share": 0.0,
            "ttm_eps": None,
            "debt_to_equity": None,
            "roe": None,
            "market_cap": 0,
            "beta": None,
            "error": str(e)
        }

def get_sp500_yield():
    """
    Fetches the current S&P 500 dividend yield.
    Yahoo Finance doesn't consistently provide this data, so we use a reasonable default.
    """
    try:
        # ^GSPC is the Yahoo Finance ticker for S&P 500
        # Workaround: Fetching yield from SPY ETF since yfinance usually provides it for ETFs,
        # unlike for the base ^GSPC index where the yield field is often absent in .info.
        sp500 = yf.Ticker("SPY")
        sp500_info = sp500.info
        raw_yield = sp500_info.get('dividendYield', 0)

        # Normalize the yield value
        if raw_yield > 0:
            sp500_yield = round(raw_yield, 2)
        else:
            sp500_yield = 1.5 # Default yield if not found
        
        logger.info(f"--- S&P 500 Yield: {sp500_yield:.2f}% ---")
        return sp500_yield
    except Exception as e:
        logger.error(f"Error fetching S&P 500 yield: {e}")
        # Return a reasonable default value
        default_yield = 1.5
        logger.info(f"--- Using default S&P 500 Yield: {default_yield}% ---")
        return default_yield