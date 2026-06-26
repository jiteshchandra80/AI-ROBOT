import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import Resume
from app.services.parser import parse_document
from app.services.gemini import GeminiService

resume_bp = Blueprint('resume', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@resume_bp.route('/', methods=['GET'])
@login_required
def index():
    # Fetch all user's uploaded resumes, sorted by newest
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.created_at.desc()).all()
    latest_resume = resumes[0] if resumes else None
    return render_template('resume.html', resumes=resumes, latest_resume=latest_resume)

@resume_bp.route('/upload', methods=['POST'])
@login_required
def upload():
    if 'resume' not in request.files:
        flash('No file part in the upload request.', 'danger')
        return redirect(url_for('resume.index'))
        
    file = request.files['resume']
    
    if file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('resume.index'))
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Unique file naming inside the upload directory
        user_upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(current_user.id))
        os.makedirs(user_upload_dir, exist_ok=True)
        
        file_path = os.path.join(user_upload_dir, filename)
        file.save(file_path)
        
        # Parse document text
        extracted_text = parse_document(file_path)
        
        if not extracted_text:
            flash('Failed to extract text from the document. Please ensure it is not scanned or corrupted.', 'danger')
            return redirect(url_for('resume.index'))
            
        # Get Gemini evaluation
        # Note: If current_user has custom api key, we use it, otherwise global config key
        api_key = current_user.gemini_api_key or current_app.config['GEMINI_API_KEY']
        
        analysis = GeminiService.analyze_resume(extracted_text, api_key=api_key)
        
        # Create DB record
        new_resume = Resume(
            user_id=current_user.id,
            filename=filename,
            extracted_text=extracted_text
        )
        # Use setters for property lists
        new_resume.skills = analysis.get('skills', [])
        new_resume.experience = analysis.get('experience', [])
        new_resume.education = analysis.get('education', [])
        new_resume.projects = analysis.get('projects', [])
        new_resume.missing_skills = analysis.get('missing_skills', [])
        new_resume.ats_score = analysis.get('ats_score', 0)
        new_resume.recommended_roles = analysis.get('recommended_roles', [])
        
        db.session.add(new_resume)
        db.session.commit()
        
        flash('Resume uploaded and analyzed successfully!', 'success')
        return redirect(url_for('resume.index'))
        
    flash('Allowed file extensions are .pdf and .docx.', 'danger')
    return redirect(url_for('resume.index'))

@resume_bp.route('/delete/<int:resume_id>', methods=['POST'])
@login_required
def delete(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()
    
    # Try deleting actual file on disk
    user_upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(current_user.id))
    file_path = os.path.join(user_upload_dir, resume.filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass
            
    db.session.delete(resume)
    db.session.commit()
    
    flash('Resume record removed.', 'success')
    return redirect(url_for('resume.index'))
