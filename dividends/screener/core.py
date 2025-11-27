from dividends.data.yahoo import fetch_stock_data, get_sp500_yield
from dividends.data.spreadsheet import (
    check_dividend_increase_history,
    get_5y_dgr,
    get_dividend_info
)
from dividends.screener.mock_checks import (
    check_dividend_safety_score_mock,
    check_credit_rating_mock,
    check_eps_growth_consistency_mock,
    check_fcf_consistency_mock,
    check_competitive_moat_mock,
    check_shares_outstanding_trend_mock,
    perform_10_year_old_test_mock,
    check_valuation_mock,
    check_diversification_mock
)
from dividends.utils.logger import logger

def screen_stock(ticker, sp500_yield=None):
    """
    Runs the automatable and mock checks for a given stock ticker.
    """
    results = {"ticker": ticker, "status": "Undetermined", "reasons": [], "manual_checks": []}
    manual_checks_list = []

    # --- Fetch Data (Using Real Data) ---
    stock_data = fetch_stock_data(ticker)
    
    # Store basic stock info
    results["company"] = stock_data.get("company", "Unknown")
    results["price"] = stock_data.get("price", 0)
    results["yield"] = stock_data.get("dividend_yield", 0)
    
    # Check if we had an error fetching data
    if "error" in stock_data:
        results["status"] = "Error"
        results["reasons"].append(f"Error fetching data: {stock_data['error']}")
        return results

    # --- Get Dividend History and Growth Data ---
    div_info = get_dividend_info(ticker)
    results["div_info"] = div_info
    
    if div_info["found"]:
        # Add these to the results for easy viewing
        results["consecutive_years"] = div_info["consecutive_years"]
        results["dgr_5y"] = div_info["dgr_5y"]
    
    # --- Run Checks ---

    # 1.1 Check if Dividend is Paid
    if not stock_data["pays_dividend"]:
        results["status"] = "Fail"
        results["reasons"].append("1.1: Does not pay dividend")
        return results # Stop checks if no dividend

    # 1.2 Check Minimum Dividend Yield
    min_yield_threshold = 2.0
    if stock_data["dividend_yield"] < min_yield_threshold:
        results["status"] = "Fail"
        results["reasons"].append(f"1.2: Yield ({stock_data['dividend_yield']:.2f}%) below threshold ({min_yield_threshold}%)")
    if sp500_yield is not None and stock_data["dividend_yield"] <= sp500_yield:
         # This check might fail even if above the fixed threshold, depending on S&P yield
        if results["status"] != "Fail": # Avoid adding duplicate fail reasons if already failed 1.2 threshold
             results["status"] = "Fail"
             results["reasons"].append(f"1.2: Yield ({stock_data['dividend_yield']:.2f}%) not above S&P 500 yield ({sp500_yield:.2f}%)")

    # 1.3 Check History of Consecutive Dividend Increases
    hist_check, years = check_dividend_increase_history(ticker)
    results["consecutive_years"] = years
    
    if hist_check == False:
        results["status"] = "Fail"
        results["reasons"].append(f"1.3: Less than 5 years of consecutive dividend increases ({years} years)")
    elif hist_check == 'Data Missing':
        results["status"] = "Warning" # Or Fail, depending on strictness
        results["reasons"].append("1.3: Dividend increase history data missing (not found in spreadsheet)")

    # 1.4 Check Dividend Growth Rate (Chowder Number)
    five_y_dgr = get_5y_dgr(ticker)
    results["dgr_5y"] = five_y_dgr
    
    if five_y_dgr is None:
        results["status"] = "Warning" # Or Fail
        results["reasons"].append("1.4: 5Y DGR data missing for Chowder Number calc (not found in spreadsheet)")
    else:
        chowder_threshold = 11 # TODO: Adjust for sector if possible
        chowder_number = stock_data["dividend_yield"] + five_y_dgr
        results["chowder_number"] = round(chowder_number, 2)
        
        if chowder_number < chowder_threshold:
            results["status"] = "Fail"
            results["reasons"].append(f"1.4: Chowder Number ({chowder_number:.2f}) below threshold ({chowder_threshold})")

    # 2.1 Check Payout Ratio
    max_payout_ratio = 60.0
    if stock_data["ttm_eps"] is not None and stock_data["ttm_eps"] > 0: # Avoid division by zero/negative EPS
        payout_ratio = (stock_data["dividend_per_share"] / stock_data["ttm_eps"]) * 100
        results["payout_ratio"] = round(payout_ratio, 2)
        
        if payout_ratio >= max_payout_ratio:
            results["status"] = "Fail"
            results["reasons"].append(f"2.1: Payout Ratio ({payout_ratio:.1f}%) >= threshold ({max_payout_ratio}%)")
    elif stock_data["ttm_eps"] is not None: # Handle zero/negative EPS case
        results["status"] = "Warning" # Or Fail
        results["reasons"].append(f"2.1: Cannot calculate Payout Ratio reliably (TTM EPS <= 0)")

    # 2.2 Dividend Safety Score (Mock - Paid)
    ssd_check = check_dividend_safety_score_mock(ticker)
    # No action, just notes it's skipped

    # 2.3 Credit Rating (Mock - Paid)
    credit_check = check_credit_rating_mock(ticker)
    # No action, just notes it's skipped

    # 2.4 Check Leverage Ratio (Debt/Equity)
    max_leverage_ratio = 0.5
    if stock_data["debt_to_equity"] is not None and stock_data["debt_to_equity"] >= max_leverage_ratio:
        # Typically a warning unless very high, depends on sector/preference
        results["status"] = "Warning" if results["status"] != "Fail" else "Fail"
        results["reasons"].append(f"2.4: Leverage (D/E) ({stock_data['debt_to_equity']:.2f}) >= preferred limit ({max_leverage_ratio})")
    elif stock_data["debt_to_equity"] is None:
        results["status"] = "Warning" if results["status"] != "Fail" else "Fail"
        results["reasons"].append("2.4: Debt/Equity ratio data missing")

    # 2.5 EPS Growth Consistency (Mock - Manual)
    manual_checks_list.append(check_eps_growth_consistency_mock(ticker))

    # 2.6 FCF Consistency (Mock - Manual)
    manual_checks_list.append(check_fcf_consistency_mock(ticker))

    # 2.7 Competitive Moat (Mock - Paid)
    moat_check = check_competitive_moat_mock(ticker)
    # No action, just notes it's skipped

    # 2.8 Shares Outstanding Trend (Mock - Manual)
    manual_checks_list.append(check_shares_outstanding_trend_mock(ticker))

    # 2.9 Check Return on Equity (ROE)
    min_roe = 15.0
    if stock_data["roe"] is not None and stock_data["roe"] < min_roe:
        results["status"] = "Warning" if results["status"] != "Fail" else "Fail"
        results["reasons"].append(f"2.9: ROE ({stock_data['roe']:.2f}%) < target ({min_roe}%)")
    elif stock_data["roe"] is None:
        results["status"] = "Warning" if results["status"] != "Fail" else "Fail"
        results["reasons"].append("2.9: ROE data missing")

    # 2.10 Check Market Capitalization
    min_market_cap = 2_000_000_000
    if stock_data["market_cap"] < min_market_cap:
        results["status"] = "Fail"
        results["reasons"].append(f"2.10: Market Cap ({stock_data['market_cap']:,}) < threshold ({min_market_cap:,})")

    # 2.11 Check Beta
    max_beta = 1.0
    if stock_data["beta"] is not None and stock_data["beta"] >= max_beta:
        results["status"] = "Warning" if results["status"] != "Fail" else "Fail"
        results["reasons"].append(f"2.11: Beta ({stock_data['beta']:.2f}) >= threshold ({max_beta})")
    elif stock_data["beta"] is None:
        results["status"] = "Warning" if results["status"] != "Fail" else "Fail"
        results["reasons"].append("2.11: Beta data missing")

    # 2.12 "10-Year-Old Test" (Mock - Manual)
    manual_checks_list.append(perform_10_year_old_test_mock(ticker))

    # 3.1 Valuation (Mock - Manual/Difficult Free)
    manual_checks_list.append(check_valuation_mock(ticker))

    # 4. Diversification (Mock - Manual)
    manual_checks_list.append(check_diversification_mock(ticker))

    # --- Finalize Status ---
    if results["status"] == "Undetermined":
        results["status"] = "Pass Initial Screen" # Passed all automatable Fail checks

    results["manual_checks"] = [check for check in manual_checks_list if check == 'Manual Check Required']

    # Add notes about skipped checks
    results["notes"] = [
        "Skipped Check 2.2 (SSD Score - Paid)",
        "Skipped Check 2.3 (Credit Rating - Paid)",
        "Skipped Check 2.7 (Moat Rating - Paid)"
    ]

    return results