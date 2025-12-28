"""
Simple Flask test to verify Flask works
"""
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def index():
    return '<h1>Flask is Working!</h1><p>If you see this, Flask is running correctly.</p>'

@app.route('/test')
def test():
    return jsonify({'status': 'ok', 'message': 'Flask test endpoint works'})

if __name__ == '__main__':
    print("Starting simple Flask test server...")
    print("Open: http://localhost:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)

