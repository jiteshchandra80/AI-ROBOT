import os
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, current_app, send_file
from flask_login import login_required, current_user
from app import db
from app.models import Interview, InterviewQuestion, User
from app.services.gemini import GeminiService
from app.services.pdf_gen import generate_report_pdf
import numpy as np

interview_bp = Blueprint('interview', __name__)

@interview_bp.route('/')
@login_required
def index():
    return render_template('interview_setup.html')

@interview_bp.route('/setup', methods=['POST'])
@login_required
def setup():
    interview_type = request.form.get('interview_type')
    experience_level = request.form.get('experience_level')
    difficulty = request.form.get('difficulty')
    domain = request.form.get('domain')
    custom_domain = request.form.get('custom_domain')
    total_q_val = request.form.get('total_questions')
    
    # Resolve domain
    if domain == 'Custom Domain' and custom_domain:
        domain = custom_domain
        
    # Resolve total questions
    if total_q_val == 'Unlimited':
        total_questions = 20  # Max ceiling, but user can click "End Interview" earlier
    else:
        total_questions = int(total_q_val)
        
    new_interview = Interview(
        user_id=current_user.id,
        interview_type=interview_type,
        experience_level=experience_level,
        difficulty=difficulty,
        domain=domain,
        total_questions=total_questions,
        status='In Progress'
    )
    
    db.session.add(new_interview)
    db.session.commit()
    
    return redirect(url_for('interview.session', interview_id=new_interview.id))

@interview_bp.route('/session/<int:interview_id>')
@login_required
def session(interview_id):
    interview = Interview.query.filter_by(id=interview_id, user_id=current_user.id).first_or_404()
    
    if interview.status == 'Completed':
        flash('This interview is already completed.', 'info')
        return redirect(url_for('interview.report', interview_id=interview.id))
        
    return render_template('interview_session.html', interview=interview)

@interview_bp.route('/session/<int:interview_id>/next_question', methods=['POST'])
@login_required
def get_next_question(interview_id):
    interview = Interview.query.filter_by(id=interview_id, user_id=current_user.id).first_or_404()
    
    if interview.status == 'Completed':
        return jsonify({"status": "completed", "redirect_url": url_for('interview.report', interview_id=interview.id)})
        
    # Check if there's an active, unanswered question
    unanswered = InterviewQuestion.query.filter_by(interview_id=interview.id, user_answer=None).first()
    if unanswered:
        return jsonify({
            "status": "continue",
            "question": unanswered.question_text,
            "category": unanswered.category or "General",
            "question_number": len(interview.questions)
        })
        
    # Check if we have completed all questions
    answered_count = InterviewQuestion.query.filter(
        InterviewQuestion.interview_id == interview.id,
        InterviewQuestion.user_answer != None
    ).count()
    
    if answered_count >= interview.total_questions:
        # Finish the interview automatically
        return _finish_interview(interview)
        
    # Generate the next question using Gemini
    # Build history context
    past_questions = InterviewQuestion.query.filter(
        InterviewQuestion.interview_id == interview.id,
        InterviewQuestion.user_answer != None
    ).all()
    
    history_data = []
    for q in past_questions:
        history_data.append({
            "question": q.question_text,
            "answer": q.user_answer,
            "score": q.score
        })
        
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    
    # Request from Gemini
    gemini_q = GeminiService.generate_question(
        domain=interview.domain,
        difficulty=interview.difficulty,
        experience_level=interview.experience_level,
        interview_type=interview.interview_type,
        history=history_data,
        api_key=api_key
    )
    
    # Save the question as unanswered
    new_q = InterviewQuestion(
        interview_id=interview.id,
        question_text=gemini_q.get('question', 'Could not generate question.'),
        category=gemini_q.get('category', 'Technical'),
        difficulty_level=interview.difficulty
    )
    
    db.session.add(new_q)
    db.session.commit()
    
    return jsonify({
        "status": "continue",
        "question": new_q.question_text,
        "category": new_q.category,
        "question_number": answered_count + 1
    })

@interview_bp.route('/session/<int:interview_id>/submit_answer', methods=['POST'])
@login_required
def submit_answer(interview_id):
    interview = Interview.query.filter_by(id=interview_id, user_id=current_user.id).first_or_404()
    
    if interview.status == 'Completed':
        return jsonify({"status": "completed", "redirect_url": url_for('interview.report', interview_id=interview.id)})
        
    data = request.get_json() or {}
    user_answer = data.get('answer', '').strip()
    
    if not user_answer:
        return jsonify({"error": "Answer cannot be empty."}), 400
        
    # Find current active unanswered question
    q = InterviewQuestion.query.filter_by(interview_id=interview.id, user_answer=None).first()
    if not q:
        return jsonify({"error": "No active question found to answer. Please load the next question."}), 400
        
    q.user_answer = user_answer
    db.session.commit()
    
    # Evaluate the answer using Gemini
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    eval_res = GeminiService.evaluate_answer(q.question_text, user_answer, api_key=api_key)
    
    # Map scores & details
    q.score = eval_res.get('score', 5)
    q.technical_accuracy = eval_res.get('technical_accuracy', 5)
    q.logical_thinking = eval_res.get('logical_thinking', 5)
    q.communication_skills = eval_res.get('communication_skills', 5)
    q.confidence = eval_res.get('confidence', 5)
    q.clarity = eval_res.get('clarity', 5)
    q.completeness = eval_res.get('completeness', 5)
    q.problem_solving = eval_res.get('problem_solving', 5)
    q.professionalism = eval_res.get('professionalism', 5)
    
    q.strengths = eval_res.get('strengths', [])
    q.weaknesses = eval_res.get('weaknesses', [])
    q.missing_concepts = eval_res.get('missing_concepts', [])
    q.correct_answer = eval_res.get('correct_answer', '')
    q.better_sample_answer = eval_res.get('better_sample_answer', '')
    q.learning_resources = eval_res.get('learning_resources', [])
    
    db.session.commit()
    
    # Check if we should stop
    answered_count = InterviewQuestion.query.filter(
        InterviewQuestion.interview_id == interview.id,
        InterviewQuestion.user_answer != None
    ).count()
    
    if answered_count >= interview.total_questions:
        return _finish_interview(interview)
        
    return jsonify({"status": "continue"})

@interview_bp.route('/session/<int:interview_id>/finish', methods=['POST'])
@login_required
def finish_early(interview_id):
    """Allows ending the session before completing the configured question count."""
    interview = Interview.query.filter_by(id=interview_id, user_id=current_user.id).first_or_404()
    
    # Delete the active unanswered question if it exists
    unanswered = InterviewQuestion.query.filter_by(interview_id=interview.id, user_answer=None).first()
    if unanswered:
        db.session.delete(unanswered)
        db.session.commit()
        
    return _finish_interview(interview)

def _finish_interview(interview):
    """Internal helper to aggregate, run final report compiling, and save overall evaluation states."""
    answered_qs = InterviewQuestion.query.filter(
        InterviewQuestion.interview_id == interview.id,
        InterviewQuestion.user_answer != None
    ).all()
    
    if not answered_qs:
        # No questions answered, just cancel
        db.session.delete(interview)
        db.session.commit()
        return jsonify({"status": "cancelled", "redirect_url": url_for('dashboard.index')})
        
    # Calculate average sub-scores
    tech_scores = [q.technical_accuracy or 0 for q in answered_qs]
    logical_scores = [q.logical_thinking or 0 for q in answered_qs]
    comm_scores = [q.communication_skills or 0 for q in answered_qs]
    conf_scores = [q.confidence or 0 for q in answered_qs]
    prob_scores = [q.problem_solving or 0 for q in answered_qs]
    prof_scores = [q.professionalism or 0 for q in answered_qs]
    
    interview.technical_score = round(float(np.mean(tech_scores)), 1)
    # HR score can be a blend of communication, professionalism, and logic
    interview.hr_score = round(float(np.mean([comm_scores, prof_scores])), 1)
    interview.communication_score = round(float(np.mean(comm_scores)), 1)
    interview.confidence_score = round(float(np.mean(conf_scores)), 1)
    interview.problem_solving_score = round(float(np.mean(prob_scores)), 1)
    interview.behavioral_score = round(float(np.mean(logical_scores)), 1)
    interview.professionalism_score = round(float(np.mean(prof_scores)), 1)
    
    interview.overall_score = round(float(np.mean([q.score or 0 for q in answered_qs])), 1)
    
    # Call Gemini to compile the executive evaluation review
    qa_list = []
    for q in answered_qs:
        qa_list.append({
            "question": q.question_text,
            "answer": q.user_answer,
            "score": q.score or 5
        })
        
    api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
    report = GeminiService.generate_overall_report(
        interview_type=interview.interview_type,
        domain=interview.domain,
        experience_level=interview.experience_level,
        qa_list=qa_list,
        api_key=api_key
    )
    
    # Map report evaluations
    interview.readiness_score = report.get('readiness_score', 50)
    interview.recommended_job_level = report.get('recommended_job_level', 'Associate')
    interview.result_summary = report.get('result_summary', 'Average')
    interview.ai_summary = report.get('ai_summary', '')
    
    interview.strengths = report.get('strengths', [])
    interview.weaknesses = report.get('weaknesses', [])
    interview.areas_to_improve = report.get('areas_to_improve', [])
    interview.recommended_courses = report.get('recommended_courses', [])
    interview.practice_topics = report.get('practice_topics', [])
    
    interview.status = 'Completed'
    db.session.commit()
    
    return jsonify({"status": "completed", "redirect_url": url_for('interview.report', interview_id=interview.id)})

@interview_bp.route('/report/<int:interview_id>')
@login_required
def report(interview_id):
    interview = Interview.query.filter_by(id=interview_id, user_id=current_user.id).first_or_404()
    
    if interview.status != 'Completed':
        flash('This interview is still in progress.', 'warning')
        return redirect(url_for('interview.session', interview_id=interview.id))
        
    return render_template('report.html', interview=interview)

@interview_bp.route('/report/<int:interview_id>/download')
@login_required
def download_report(interview_id):
    interview = Interview.query.filter_by(id=interview_id, user_id=current_user.id).first_or_404()
    
    if interview.status != 'Completed':
        flash('Report is only available for completed interviews.', 'warning')
        return redirect(url_for('interview.session', interview_id=interview.id))
        
    # Generate PDF in a temporary folder under instance/reports
    reports_dir = os.path.join(current_app.root_path, '..', 'instance', 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    
    pdf_filename = f"Interview_Report_{interview.id}.pdf"
    pdf_path = os.path.join(reports_dir, pdf_filename)
    
    # Trigger generator
    generate_report_pdf(interview, current_user, pdf_path)
    
    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=f"{current_user.name.replace(' ', '_')}_{interview.domain.replace(' ', '_')}_Report.pdf",
        mimetype='application/pdf'
    )
