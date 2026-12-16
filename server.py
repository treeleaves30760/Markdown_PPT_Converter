from flask import Flask, jsonify, request

from src.converter.http_api import convert_request

app = Flask(__name__)


@app.route('/api/healthcheck')
def healthcheck():
    return jsonify({'status': 'healthy'})


@app.route('/convert', methods=['POST', 'OPTIONS'])
def convert():
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
    else:
        response = app.make_response(convert_request())
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response


if __name__ == '__main__':
    app.run()
