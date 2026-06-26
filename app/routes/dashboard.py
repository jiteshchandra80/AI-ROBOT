from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Interview, Resume, CodingSubmission
import numpy as np

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    # Fetch user's completed interviews
    interviews = Interview.query.filter_by(user_id=current_user.id).order_by(Interview.created_at.asc()).all()
    completed_interviews = [i for i in interviews if i.status == 'Completed']
    
    total_interviews = len(completed_interviews)
    
    # Defaults
    overall_readiness = 0
    avg_technical = 0
    avg_hr = 0
    avg_communication = 0
    avg_confidence = 0
    avg_problem_solving = 0
    avg_professionalism = 0
    improvement_pct = 0
    
    # If completed interviews exist, calculate averages
    if total_interviews > 0:
        overall_readiness = int(np.mean([i.readiness_score or 0 for i in completed_interviews]))
        avg_technical = round(float(np.mean([i.technical_score or 0 for i in completed_interviews])), 1)
        avg_hr = round(float(np.mean([i.hr_score or 0 for i in completed_interviews])), 1)
        avg_communication = round(float(np.mean([i.communication_score or 0 for i in completed_interviews])), 1)
        avg_confidence = round(float(np.mean([i.confidence_score or 0 for i in completed_interviews])), 1)
        avg_problem_solving = round(float(np.mean([i.problem_solving_score or 0 for i in completed_interviews])), 1)
        avg_professionalism = round(float(np.mean([i.professionalism_score or 0 for i in completed_interviews])), 1)
        
        # Calculate Improvement Percentage: Latest vs First
        if total_interviews > 1:
            first_score = completed_interviews[0].readiness_score or 0
            latest_score = completed_interviews[-1].readiness_score or 0
            if first_score > 0:
                improvement_pct = round(((latest_score - first_score) / first_score) * 100, 1)
            else:
                improvement_pct = latest_score * 10.0 # simple fallback scale
        else:
            improvement_pct = 0.0

    # Chart Data Compilation
    dates_list = [i.created_at.strftime('%m/%d %H:%M') for i in completed_interviews]
    scores_list = [i.readiness_score or 0 for i in completed_interviews]
    confidence_list = [int((i.confidence_score or 0) * 10) for i in completed_interviews] # Scale confidence out of 100 for graph symmetry
    
    # Topic/Domain-wise scores for Bar Chart
    domains_mapped = {}
    for i in completed_interviews:
        domain = i.domain
        score = i.readiness_score or 0
        if domain not in domains_mapped:
            domains_mapped[domain] = []
        domains_mapped[domain].append(score)
        
    domain_labels = list(domains_mapped.keys())
    domain_scores = [int(np.mean(domains_mapped[d])) for d in domain_labels]

    # Latest Resume
    resume = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.created_at.desc()).first()
    
    # Recent Code Submissions
    submissions = CodingSubmission.query.filter_by(user_id=current_user.id).order_by(CodingSubmission.created_at.desc()).limit(5).all()

    return render_template(
        'dashboard.html',
        total_interviews=total_interviews,
        overall_readiness=overall_readiness,
        avg_technical=avg_technical,
        avg_hr=avg_hr,
        avg_communication=avg_communication,
        avg_confidence=avg_confidence,
        avg_problem_solving=avg_problem_solving,
        avg_professionalism=avg_professionalism,
        improvement_pct=improvement_pct,
        dates_list=dates_list,
        scores_list=scores_list,
        confidence_list=confidence_list,
        domain_labels=domain_labels,
        domain_scores=domain_scores,
        recent_interviews=completed_interviews[::-1][:5], # Last 5 completed interviews
        resume=resume,
        recent_submissions=submissions
    )
