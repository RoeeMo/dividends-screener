import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-for-dividend-screener'
    MAX_WORKERS = 10  # Maximum concurrent workers for stock processing