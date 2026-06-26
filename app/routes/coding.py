import os
import re
import json
import tempfile
import subprocess
import sys
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app import db
from app.models import CodingChallenge, CodingSubmission
from app.services.gemini import GeminiService

coding_bp = Blueprint('coding', __name__)

@coding_bp.route('/')
@login_required
def index():
    challenges = CodingChallenge.query.all()
    # Fetch user submissions to show status
    submissions = CodingSubmission.query.filter_by(user_id=current_user.id).all()
    
    # Map challenge completion status
    completed_ids = {s.challenge_id for s in submissions if s.score >= 80}
    attempted_ids = {s.challenge_id for s in submissions}
    
    return render_template(
        'coding.html',
        challenges=challenges,
        completed_ids=completed_ids,
        attempted_ids=attempted_ids
    )

@coding_bp.route('/challenge/<int:challenge_id>')
@login_required
def challenge(challenge_id):
    challenge = CodingChallenge.query.get_or_404(challenge_id)
    # Fetch user's latest submission for this challenge to restore code
    latest_sub = CodingSubmission.query.filter_by(
        user_id=current_user.id,
        challenge_id=challenge.id
    ).order_by(CodingSubmission.created_at.desc()).first()
    
    code = latest_sub.submitted_code if latest_sub else challenge.starter_code
    
    return render_template(
        'coding_workspace.html',
        challenge=challenge,
        code=code,
        latest_sub=latest_sub
    )

@coding_bp.route('/challenge/<int:challenge_id>/run', methods=['POST'])
@login_required
def run_code(challenge_id):
    challenge = CodingChallenge.query.get_or_404(challenge_id)
    data = request.get_json() or {}
    code = data.get('code', '').strip()
    
    if not code:
        return jsonify({"error": "No code submitted."}), 400
        
    passed, total, output = _execute_tests(code, challenge)
    return jsonify({
        "passed": passed,
        "total": total,
        "output": output
    })

@coding_bp.route('/challenge/<int:challenge_id>/submit', methods=['POST'])
@login_required
def submit_code(challenge_id):
    challenge = CodingChallenge.query.get_or_404(challenge_id)
    data = request.get_json() or {}
    code = data.get('code', '').strip()
    
    if not code:
        return jsonify({"error": "No code submitted."}), 400
        
    # First, run locally to check test cases
    passed, total, output = _execute_tests(code, challenge)
    
    # Run AI analysis using Gemini
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    ai_review = GeminiService.review_code(
        challenge_title=challenge.title,
        challenge_desc=challenge.description,
        code=code,
        runtime_output=output,
        api_key=api_key
    )
    
    # Calculate code correctness ratio
    test_score = int((passed / total) * 100) if total > 0 else 0
    # Overall score can be weighted average of test score (60%) and AI score (40%)
    ai_score = ai_review.get('score', 50)
    final_score = int((test_score * 0.6) + (ai_score * 0.4))
    
    submission = CodingSubmission(
        user_id=current_user.id,
        challenge_id=challenge.id,
        submitted_code=code,
        execution_output=output,
        passed_test_cases=passed,
        total_test_cases=total,
        score=final_score,
        time_complexity=ai_review.get('time_complexity', 'Unknown'),
        space_complexity=ai_review.get('space_complexity', 'Unknown'),
        code_review=ai_review.get('code_review', ''),
        optimization_tips=ai_review.get('optimization_tips', '')
    )
    
    db.session.add(submission)
    db.session.commit()
    
    return jsonify({
        "status": "success",
        "redirect_url": url_for('coding.submission_detail', submission_id=submission.id)
    })

@coding_bp.route('/submission/<int:submission_id>')
@login_required
def submission_detail(submission_id):
    submission = CodingSubmission.query.filter_by(id=submission_id, user_id=current_user.id).first_or_404()
    challenge = CodingChallenge.query.get(submission.challenge_id)
    return render_template('coding_report.html', submission=submission, challenge=challenge)


def _execute_tests(code, challenge):
    """Safely runs the code against the test cases in a subprocess sandbox."""
    # Find the function name in the starter code (e.g. def two_sum(...) -> two_sum)
    match = re.search(r'def\s+(\w+)\s*\(', challenge.starter_code)
    if not match:
        return 0, 0, "Error: Could not locate entry point function signature."
        
    func_name = match.group(1)
    test_cases = challenge.test_cases
    
    # Construct wrapper test script
    # Standardize output lines to parse PASSED or FAILED
    test_runner_script = f"""
{code}

import json

tests = {json.dumps(test_cases)}
passed = 0

for idx, t in enumerate(tests):
    try:
        # Check if function exists
        if '{func_name}' not in globals():
            print(f"CASE_{{idx}}: ERROR | Function '{func_name}' is not defined")
            continue
            
        kwargs = t["input"]
        res = {func_name}(**kwargs)
        
        expected = t["expected"]
        
        # Custom equality checks
        if isinstance(expected, list) and isinstance(res, list):
            is_equal = sorted(res) == sorted(expected)
        else:
            is_equal = res == expected
            
        if is_equal:
            print(f"CASE_{{idx}}: PASS")
            passed += 1
        else:
            print(f"CASE_{{idx}}: FAIL | Expected {{expected}}, got {{res}}")
    except Exception as e:
        print(f"CASE_{{idx}}: ERROR | {{str(e)}}")
        
print(f"TOTAL_PASSED: {{passed}}")
"""
    
    # Write to a temporary file
    temp_dir = tempfile.gettempdir()
    temp_file_path = os.path.join(temp_dir, f"sandbox_{current_user.id}.py")
    
    with open(temp_file_path, "w") as f:
        f.write(test_runner_script)
        
    try:
        # Execute the python script with strict timeout
        result = subprocess.run(
            [sys.executable, temp_file_path],
            capture_output=True,
            text=True,
            timeout=2.0
        )
        
        output = result.stdout
        errors = result.stderr
        
        # If execution succeeded, parse stdout for passes
        passed = 0
        total = len(test_cases)
        
        if errors:
            output += "\n--- Run-Time Error Stderr ---\n" + errors
            
        # Parse output for PASSED cases
        for line in output.split('\n'):
            if line.startswith("TOTAL_PASSED:"):
                try:
                    passed = int(line.split(":")[1].strip())
                except ValueError:
                    pass
                    
        # Cleanup file
        os.remove(temp_file_path)
        return passed, total, output
        
    except subprocess.TimeoutExpired:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        return 0, len(test_cases), "Execution Error: Run-Time Timeout (Exceeded 2 seconds limit)."
    except Exception as e:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        return 0, len(test_cases), f"Execution Error: {str(e)}"
