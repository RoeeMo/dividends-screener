from flask import Blueprint, request, render_template
from app.services.screener_service import (
    get_available_categories,
    screen_tickers,
    get_tickers_from_category
)
from app.utils.response_utils import success_response, error_response

api_bp = Blueprint('api', __name__, url_prefix='/api')
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Serve the main HTML template"""
    return render_template('index.html')

@api_bp.route('/screen', methods=['POST'])
def screen_stocks():
    """
    Screen stocks based on provided tickers or category
    
    Request body:
    {
        "tickers": ["AAPL", "MSFT"],  # Optional - directly specify tickers to screen
        "category": "champions",       # Optional - use predefined category
        "limit": 10                    # Optional - limit number of results
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return error_response("No data provided", 400)
            
        # Get tickers to screen - either directly provided or from category
        tickers = data.get('tickers', [])
        category = data.get('category')
        limit = data.get('limit')
        
        if not tickers and not category:
            return error_response("Either tickers or category must be provided", 400)
            
        if category:
            tickers = get_tickers_from_category(category)
            if not tickers:
                return error_response(f"No tickers found in category: {category}", 404)
        
        # Apply limit if specified
        if limit and isinstance(limit, int) and limit > 0 and limit < len(tickers):
            tickers = tickers[:limit]
            
        # Execute the screening process
        results = screen_tickers(tickers)
        
        # Return results
        return success_response(results)
        
    except Exception as e:
        return error_response(str(e))

@api_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get available stock categories from the spreadsheet"""
    try:
        categories = get_available_categories()
        return success_response(categories)
    except Exception as e:
        return error_response(str(e))

@api_bp.route('/tickers/<category>', methods=['GET'])
def get_category_tickers(category):
    """Get tickers for a specific category"""
    try:
        limit = request.args.get('limit', type=int)
        tickers = get_tickers_from_category(category)
        
        if not tickers:
            return error_response(f"No tickers found for category: {category}", 404)
            
        # Apply limit if specified
        if limit and limit > 0 and limit < len(tickers):
            tickers = tickers[:limit]
            
        return success_response(tickers)
    except Exception as e:
        return error_response(str(e))