from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from app.services.gemini import GeminiService

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template('chat.html')

@chat_bp.route('/message', methods=['POST'])
@login_required
def message():
    data = request.get_json() or {}
    user_message = data.get('message', '').strip()
    history = data.get('history', [])
    
    if not user_message:
        return jsonify({"error": "Message content cannot be empty."}), 400
        
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    reply = GeminiService.generate_chat_response(history, user_message, api_key=api_key)
    
    return jsonify({"reply": reply})
