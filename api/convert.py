import sys
from pathlib import Path

from flask import Flask, jsonify, request

# Also support execution as `python api/convert.py` from a source checkout.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.converter.http_api import convert_request

app = Flask(__name__)


@app.after_request
def handle_cors(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
    return response


@app.route('/api/convert', methods=['POST', 'OPTIONS'])
def convert():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'})
    return convert_request()


if __name__ == '__main__':
    app.run()
