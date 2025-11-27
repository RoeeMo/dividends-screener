import logging

class DividendLogger:
    def __init__(self, verbose=False):
        self.logger = logging.getLogger('dividend_screener')
        self.logger.setLevel(logging.INFO if verbose else logging.WARNING)
        
        # Remove any existing handlers to avoid duplicates
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Create console handler
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(message)s')  # Simple format just showing the message
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def info(self, message):
        """Log informational messages (only shown in verbose mode)"""
        self.logger.info(message)
        
    def warning(self, message):
        """Log warnings (always shown)"""
        self.logger.warning(message)
        
    def error(self, message):
        """Log errors (always shown)"""
        self.logger.error(message)

# Initialize a default logger (will be replaced in main.py)
logger = DividendLogger(verbose=False)