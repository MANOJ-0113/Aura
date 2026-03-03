from flask import Flask, request, jsonify, send_from_directory
import os
import shutil
import json
import subprocess
import sys

app = Flask(__name__)

# Path configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, 'static')  # for form.html
TEMPLATE_DIR = os.path.join(BASE_DIR, 'template_chatbot')
CHATBOT_BASE = os.path.join(BASE_DIR, 'chatbots')

# Ensure folders exist
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(TEMPLATE_DIR, exist_ok=True)
os.makedirs(CHATBOT_BASE, exist_ok=True)

@app.route('/')
def index():
    return send_from_directory('static', 'form.html')

@app.route('/create-chatbot', methods=['POST'])
def create_chatbot():
    data = request.get_json()
    chatbot_name = data.get('chatbotName')
    api_key = data.get('apiKey')

    if not chatbot_name or not api_key:
        return jsonify({'message': 'Missing data!'}), 400

    chatbot_folder = os.path.join(CHATBOT_BASE, chatbot_name)

    if os.path.exists(chatbot_folder):
        return jsonify({'message': f'Chatbot "{chatbot_name}" already exists!'}), 409

    try:
        # Step 1: Copy the template into the chatbot folder
        shutil.copytree(TEMPLATE_DIR, chatbot_folder)

        # ✅ Step 2: Save data in the format {"Aura": "hggjhhjwhatever"}
        config = {
            chatbot_name: api_key
        }

        data_json_path = os.path.join(chatbot_folder, 'data.json')
        with open(data_json_path, 'w') as f:
            json.dump(config, f, indent=4)

        # Step 3: Launch server.py inside the chatbot folder
        server_path = os.path.join(chatbot_folder, 'server.py')
        if os.path.exists(server_path):
            subprocess.Popen([sys.executable, server_path], cwd=chatbot_folder)
        else:
            return jsonify({'message': 'server.py not found in the chatbot folder!'}), 500

        return jsonify({'message': f'Chatbot "{chatbot_name}" created and server started!'}), 200

    except Exception as e:
        return jsonify({'message': f'Error: {str(e)}'}), 500

# Serve chatbot files
@app.route('/chatbots/<chatbot_name>/<path:filename>')
def serve_chatbot_file(chatbot_name, filename):
    chatbot_folder = os.path.join(CHATBOT_BASE, chatbot_name)
    return send_from_directory(chatbot_folder, filename)

if __name__ == '__main__':
    app.run(debug=True)
