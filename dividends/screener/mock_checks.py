from dividends.utils.logger import logger

def check_dividend_safety_score_mock(ticker):
    """
    MOCK FUNCTION (Paid): Checks the Simply Safe Dividends score (> 60).
    This requires a paid subscription. Returns 'Skipped - Paid Data'.
    """
    logger.info(f"--- MOCK (Paid): Checking SSD Score for {ticker} (Skipped) ---")
    return 'Skipped - Paid Data'

def check_credit_rating_mock(ticker):
    """
    MOCK FUNCTION (Paid): Checks if the credit rating is Investment Grade (BBB-/Baa3 or higher).
    This requires paid access to rating agency data. Returns 'Skipped - Paid Data'.
    """
    logger.info(f"--- MOCK (Paid): Checking Credit Rating for {ticker} (Skipped) ---")
    return 'Skipped - Paid Data'

def check_eps_growth_consistency_mock(ticker):
    """
    MOCK FUNCTION (Manual): Placeholder for manually checking 5-10 year EPS growth consistency.
    Requires manual lookup in SEC filings or financial data sites. Returns 'Manual Check Required'.
    """
    logger.info(f"--- MOCK (Manual): Recording need for EPS consistency check for {ticker} ---")
    return 'Manual Check Required'

def check_fcf_consistency_mock(ticker):
    """
    MOCK FUNCTION (Manual): Placeholder for manually checking 10 years of positive FCF per share.
    Requires manual lookup/calculation from SEC filings. Returns 'Manual Check Required'.
    """
    logger.info(f"--- MOCK (Manual): Recording need for FCF consistency check for {ticker} ---")
    return 'Manual Check Required'

def check_competitive_moat_mock(ticker):
    """
    MOCK FUNCTION (Paid): Checks Morningstar Economic Moat rating.
    Requires a paid subscription. Returns 'Skipped - Paid Data'.
    """
    logger.info(f"--- MOCK (Paid): Checking Morningstar Moat for {ticker} (Skipped) ---")
    return 'Skipped - Paid Data'

def check_shares_outstanding_trend_mock(ticker):
    """
    MOCK FUNCTION (Manual): Placeholder for manually checking the trend of shares outstanding.
    Requires manual lookup in SEC filings. Returns 'Manual Check Required'.
    """
    logger.info(f"--- MOCK (Manual): Recording need for shares outstanding trend check for {ticker} ---")
    return 'Manual Check Required'

def perform_10_year_old_test_mock(ticker):
    """
    MOCK FUNCTION (Manual): Placeholder for the qualitative '10-Year-Old Test'.
    Requires manual research into the company's business model. Returns 'Manual Check Required'.
    """
    logger.info(f"--- MOCK (Manual): Recording need for '10-Year-Old Test' for {ticker} ---")
    return 'Manual Check Required'

def check_valuation_mock(ticker):
    """
    MOCK FUNCTION (Manual/Difficult Free): Placeholder for performing a valuation check.
    Requires manual comparison (e.g., P/E vs industry) or paid tools for accurate historical comparison.
    Returns 'Manual Check Required'.
    """
    logger.info(f"--- MOCK (Manual): Recording need for valuation check for {ticker} ---")
    return 'Manual Check Required'

def check_diversification_mock(ticker):
    """
    MOCK FUNCTION (Manual): Placeholder for assessing portfolio diversification impact.
    Requires knowledge of your existing portfolio. Returns 'Manual Check Required'.
    """
    logger.info(f"--- MOCK (Manual): Recording need for diversification check for {ticker} ---")
    return 'Manual Check Required'