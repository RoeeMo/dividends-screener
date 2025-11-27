# Dividend Stock Screener

A Python-based command-line tool for screening dividend stocks against quality and valuation criteria.

## Overview

This tool helps dividend investors identify high-quality dividend stocks by applying a comprehensive set of screening criteria. It fetches real-time stock data from Yahoo Finance and combines it with historical dividend growth data from a CSV file containing dividend stock information.

## Features

-   Screen individual stocks or entire lists of dividend stocks
-   Apply multiple quality and valuation filters
-   Assess key dividend metrics like yield, growth rate, and history
-   Evaluate financial health indicators (payout ratio, debt/equity, ROE)
-   Generate clear pass/fail/warning results with detailed explanations

## Project Structure

The codebase is organized into the following modules:

```
dividends/
├── __init__.py
├── main.py               # Entry point with CLI handling
├── screener/
│   ├── __init__.py
│   ├── core.py           # Core screening logic and criteria
│   └── mock_checks.py    # Mock functions for paid/manual checks
├── data/
│   ├── __init__.py
│   ├── yahoo.py          # Yahoo Finance data fetching
│   └── spreadsheet.py    # Spreadsheet data handling
└── utils/
    ├── __init__.py
    └── logger.py         # Logger setup and functions
```

## Requirements

-   Python 3.6+
-   Required packages:
    -   yfinance
    -   pandas

## Installation

1. Clone this repository
2. Install required packages:

```bash
pip install yfinance pandas
```

3. Place your dividend stock data CSV file (e.g., `stocks-2025-11-27.csv`) in the project root directory
   - The CSV should contain columns: Symbol, Stock Type, DGR 5Y, Current Div, Payouts/Year, etc.

## Usage

Basic usage:

```bash
python main.py -t AAPL
```

### Command-line Arguments

| Argument                  | Description                                                                                      |
| ------------------------- | ------------------------------------------------------------------------------------------------ |
| `-t`, `--tickers`         | One or more stock ticker symbols to screen                                                       |
| `-s`, `--use-spreadsheet` | Use tickers from the CSV file (`champions`, `contenders`, `challengers`, `kings`, or `all`)     |
| `-v`, `--verbose`         | Display detailed screening process                                                               |
| `-l`, `--limit`           | Limit the number of stocks to process                                                            |

### Examples

Screen multiple stocks:

```bash
python main.py -t AAPL MSFT JNJ
```

Screen all Dividend Champions (25+ years of consecutive increases):

```bash
python main.py -s champions
```

Screen with detailed output:

```bash
python main.py -t AAPL -v
```

Limit the number of stocks processed:

```bash
python main.py -s all -l 10
```

## Screening Criteria

The tool applies the following criteria:

1. **Dividend Quality**

    - Minimum dividend yield (2%+ and above S&P 500 average)
    - 5+ years of consecutive dividend increases
    - Chowder number (yield + 5yr growth rate) above 11

2. **Financial Health**

    - Payout ratio below 60%
    - Debt/equity ratio below 0.5
    - ROE above 15%
    - Market cap above $2 billion
    - Beta below 1.0

3. **Manual Checks** (flagged for follow-up)
    - EPS growth consistency
    - Free cash flow consistency
    - Shares outstanding trend
    - Business model sustainability
    - Valuation metrics
    - Portfolio diversification impact

## Output

Results are displayed in a clear format with:

-   Pass/warning/fail status for each stock
-   Key metrics summary (price, yield, dividend history, etc.)
-   Specific reasons for warnings or failures
-   List of required manual checks

## Development

To add new screening criteria, you can extend the existing modules:

1. Add data collection functions in `data/yahoo.py` or `data/spreadsheet.py`
2. Add new checks in `screener/core.py`
3. For checks requiring manual intervention, add placeholders in `screener/mock_checks.py`

## Notes

Some checks require paid subscriptions or manual analysis and are noted in the output:

-   Simply Safe Dividends safety score
-   Credit rating checks
-   Morningstar Economic Moat rating

## License

MIT License
