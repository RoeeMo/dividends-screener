# filepath: run.py
from app import create_app  # Make sure this is correct

app = create_app()

if __name__ == '__main__':
   app.run(debug=True, host='0.0.0.0', port=3001)