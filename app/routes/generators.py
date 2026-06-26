from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from app.services.gemini import GeminiService

generators_bp = Blueprint('generators', __name__)

# Standard HR questions
HR_QUESTIONS = [
    {"id": 1, "question": "Tell me about yourself.", "category": "Self Introduction"},
    {"id": 2, "question": "Why should we hire you?", "category": "Value Proposition"},
    {"id": 3, "question": "What are your greatest strengths and weaknesses?", "category": "Self Awareness"},
    {"id": 4, "question": "Tell me about a time you demonstrated leadership during a project crisis.", "category": "Leadership"},
    {"id": 5, "question": "Describe a conflict you had with a team member and how you resolved it.", "category": "Conflict Resolution"},
    {"id": 6, "question": "Where do you see yourself in five years?", "category": "Career Goals"},
    {"id": 7, "question": "What are your salary expectations and how do you justify them?", "category": "Salary Negotiation"}
]

@generators_bp.route('/hr', methods=['GET'])
@login_required
def hr_index():
    return render_template('hr_generator.html', questions=HR_QUESTIONS)

@generators_bp.route('/hr/generate_custom', methods=['POST'])
@login_required
def hr_generate_custom():
    category = request.form.get('category', 'General HR')
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    question = GeminiService.hr_question_generator(category, api_key=api_key)
    return jsonify({"question": question})

@generators_bp.route('/hr/evaluate', methods=['POST'])
@login_required
def hr_evaluate():
    data = request.get_json() or {}
    question = data.get('question', '').strip()
    answer = data.get('answer', '').strip()
    
    if not question or not answer:
        return jsonify({"error": "Question and answer are required."}), 400
        
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    evaluation = GeminiService.evaluate_hr_answer(question, answer, api_key=api_key)
    return jsonify(evaluation)


@generators_bp.route('/technical', methods=['GET', 'POST'])
@login_required
def tech_index():
    if request.method == 'POST':
        domain = request.form.get('domain', 'Python')
        api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
        
        # Generate 3 questions (MCQ, Scenario, Theory)
        questions = GeminiService.generate_tech_mcq_or_theory(domain, api_key=api_key)
        return jsonify({"questions": questions})
        
    return render_template('tech_generator.html')
