from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from crud import init_db, get_items, add_item, delete_item, register_user, authenticate_user
import os

app = Flask (__name__)
CORS(app)
db = init_db()


def handle_db_error(error):
    return jsonify({"error": "Database unavailable", "details": str(error)}), 503

@app.route('/') 
def home():
    return render_template("index.html")


@app.route('/api/')
def api_health():
    return jsonify({"message": "Flask App is running!"})

@app.route('/items', methods=['GET'])
@app.route('/api/items', methods=['GET'])
def read_items():
    try:
        return jsonify(get_items(db))
    except Exception as error:
        return handle_db_error(error)

@app.route('/items', methods=['POST'])
@app.route('/api/items', methods=['POST'])
def create_item():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({"error": "Name is required"}), 400

    try:
        return jsonify(add_item(db, data)), 201
    except Exception as error:
        return handle_db_error(error)

@app.route('/items/<item_id>', methods=['DELETE']) 
@app.route('/api/items/<item_id>', methods=['DELETE'])
def delete_item_route(item_id):
    try:
        return jsonify(delete_item(db, item_id))
    except Exception as error:
        return handle_db_error(error)

@app.route('/auth/register', methods=['POST'])
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or "username" not in data or "password" not in data:
        return jsonify({"error": "Username and password required"}), 400

    try:
        result = register_user(db, data)
    except Exception as error:
        return handle_db_error(error)

    if "error" in result:
        return jsonify(result), 409

    return jsonify(result), 201


@app.route('/auth/login', methods=['POST'])
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or "username" not in data or "password" not in data:
        return jsonify({"error": "Username and password required"}), 400

    try:
        result = authenticate_user(db, data)
    except Exception as error:
        return handle_db_error(error)

    if "error" in result:
        return jsonify(result), 401

    return jsonify(result), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))