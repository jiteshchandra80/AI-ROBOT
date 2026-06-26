import json
from functools import wraps
from flask import Blueprint, render_template, abort, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import User, Interview, Resume, CodingChallenge

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@login_required
@admin_required
def index():
    users = User.query.all()
    interviews = Interview.query.all()
    resumes = Resume.query.all()
    challenges = CodingChallenge.query.all()
    
    return render_template(
        'admin.html',
        users=users,
        interviews=interviews,
        resumes=resumes,
        challenges=challenges
    )

@admin_bp.route('/challenge/add', methods=['POST'])
@login_required
@admin_required
def add_challenge():
    title = request.form.get('title')
    description = request.form.get('description')
    difficulty = request.form.get('difficulty')
    category = request.form.get('category')
    starter_code = request.form.get('starter_code')
    solution = request.form.get('solution')
    test_cases_raw = request.form.get('test_cases_json')
    
    try:
        test_cases = json.loads(test_cases_raw) if test_cases_raw else []
        if not isinstance(test_cases, list):
            raise ValueError("Test cases must be a JSON array.")
            
        new_challenge = CodingChallenge(
            title=title,
            description=description,
            difficulty=difficulty,
            category=category,
            starter_code=starter_code,
            solution=solution,
            test_cases=test_cases
        )
        
        db.session.add(new_challenge)
        db.session.commit()
        flash(f"Challenge '{title}' added successfully.", 'success')
    except Exception as e:
        flash(f"Failed to add challenge: {str(e)}", 'danger')
        
    return redirect(url_for('admin.index'))

@admin_bp.route('/challenge/delete/<int:challenge_id>', methods=['POST'])
@login_required
@admin_required
def delete_challenge(challenge_id):
    challenge = CodingChallenge.query.get_or_404(challenge_id)
    title = challenge.title
    db.session.delete(challenge)
    db.session.commit()
    flash(f"Challenge '{title}' deleted successfully.", 'success')
    return redirect(url_for('admin.index'))

@admin_bp.route('/export/users', methods=['GET'])
@login_required
@admin_required
def export_users():
    users = User.query.all()
    user_data = []
    for u in users:
        user_data.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "is_admin": u.is_admin,
            "created_at": u.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            "resumes_uploaded": len(u.resumes),
            "interviews_taken": len(u.interviews)
        })
    return jsonify(user_data)
