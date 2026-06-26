import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

def generate_report_pdf(interview, user, output_path):
    """
    Generates a professional PDF interview report using ReportLab platypus flowables.
    Saves the PDF to output_path.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Custom styles to avoid modifying defaults directly
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=20
    )
    
    h1_style = ParagraphStyle(
        'H1Style',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#4f46e5'),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )

    meta_label_style = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        textColor=colors.HexColor('#475569')
    )
    
    meta_val_style = ParagraphStyle(
        'MetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=12,
        textColor=colors.HexColor('#0f172a')
    )

    story = []
    
    # Title & Subtitle Header
    story.append(Paragraph("AI Interview Coach", title_style))
    story.append(Paragraph(f"Official Performance Evaluation Report for {user.name}", subtitle_style))
    
    # Metadata Block (Table)
    metadata_data = [
        [
            Paragraph("Candidate Name:", meta_label_style), Paragraph(user.name, meta_val_style),
            Paragraph("Interview Date:", meta_label_style), Paragraph(interview.created_at.strftime('%Y-%m-%d %H:%M'), meta_val_style)
        ],
        [
            Paragraph("Domain:", meta_label_style), Paragraph(interview.domain, meta_val_style),
            Paragraph("Experience Level:", meta_label_style), Paragraph(interview.experience_level, meta_val_style)
        ],
        [
            Paragraph("Interview Type:", meta_label_style), Paragraph(interview.interview_type, meta_val_style),
            Paragraph("Difficulty Setting:", meta_label_style), Paragraph(interview.difficulty.capitalize(), meta_val_style)
        ],
        [
            Paragraph("Result Verdict:", meta_label_style), Paragraph(f"<b>{interview.result_summary or 'Completed'}</b>", meta_val_style),
            Paragraph("Recommended Job Fit:", meta_label_style), Paragraph(interview.recommended_job_level or "N/A", meta_val_style)
        ]
    ]
    
    meta_table = Table(metadata_data, colWidths=[1.5*inch, 2.0*inch, 1.5*inch, 2.0*inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#f1f5f9')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    
    story.append(meta_table)
    story.append(Spacer(1, 20))
    
    # Performance Score Table Block
    story.append(Paragraph("Performance Metrics", h1_style))
    
    score_cols = [2.2*inch, 1.6*inch, 1.6*inch, 1.6*inch]
    score_data = [
        [Paragraph("<b>Evaluation Metric</b>", meta_label_style), Paragraph("<b>Score (0-10)</b>", meta_label_style), Paragraph("<b>Category</b>", meta_label_style), Paragraph("<b>Rating</b>", meta_label_style)],
        [Paragraph("Overall Readiness", meta_val_style), Paragraph(f"{interview.readiness_score or 0}%", meta_val_style), Paragraph("Aggregate", meta_val_style), Paragraph(interview.result_summary or "Average", meta_val_style)],
        [Paragraph("Technical Competence", meta_val_style), Paragraph(f"{interview.technical_score or 0}/10", meta_val_style), Paragraph("Domain Specific", meta_val_style), Paragraph("Pass" if (interview.technical_score or 0) >= 6 else "Needs Prep", meta_val_style)],
        [Paragraph("HR Alignment", meta_val_style), Paragraph(f"{interview.hr_score or 0}/10", meta_val_style), Paragraph("Cultural Fit", meta_val_style), Paragraph("Pass" if (interview.hr_score or 0) >= 6 else "Needs Prep", meta_val_style)],
        [Paragraph("Communication Skills", meta_val_style), Paragraph(f"{interview.communication_score or 0}/10", meta_val_style), Paragraph("Soft Skills", meta_val_style), Paragraph("Pass" if (interview.communication_score or 0) >= 6 else "Needs Prep", meta_val_style)],
        [Paragraph("Confidence Score", meta_val_style), Paragraph(f"{interview.confidence_score or 0}/10", meta_val_style), Paragraph("Soft Skills", meta_val_style), Paragraph("Pass" if (interview.confidence_score or 0) >= 6 else "Needs Prep", meta_val_style)],
        [Paragraph("Problem Solving", meta_val_style), Paragraph(f"{interview.problem_solving_score or 0}/10", meta_val_style), Paragraph("Analytical", meta_val_style), Paragraph("Pass" if (interview.problem_solving_score or 0) >= 6 else "Needs Prep", meta_val_style)],
        [Paragraph("Professionalism", meta_val_style), Paragraph(f"{interview.professionalism_score or 0}/10", meta_val_style), Paragraph("Workplace Ethics", meta_val_style), Paragraph("Pass" if (interview.professionalism_score or 0) >= 6 else "Needs Prep", meta_val_style)]
    ]
    
    score_table = Table(score_data, colWidths=score_cols)
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    
    story.append(score_table)
    story.append(Spacer(1, 20))
    
    # Executive Summary
    story.append(Paragraph("AI Executive Summary", h1_style))
    story.append(Paragraph(interview.ai_summary or "No summary available.", body_style))
    story.append(Spacer(1, 15))
    
    # Strengths / Weaknesses / Areas to Improve
    strengths_items = "".join([f"<li>{s}</li>" for s in interview.strengths]) if interview.strengths else "<li>None documented</li>"
    weaknesses_items = "".join([f"<li>{w}</li>" for w in interview.weaknesses]) if interview.weaknesses else "<li>None documented</li>"
    improve_items = "".join([f"<li>{a}</li>" for a in interview.areas_to_improve]) if interview.areas_to_improve else "<li>None documented</li>"
    
    feedback_block = []
    feedback_block.append(Paragraph("Candidate Profile Review", h1_style))
    feedback_block.append(Paragraph("<b>Strengths:</b>", h2_style))
    feedback_block.append(Paragraph(f"<ul>{strengths_items}</ul>", body_style))
    feedback_block.append(Paragraph("<b>Weaknesses:</b>", h2_style))
    feedback_block.append(Paragraph(f"<ul>{weaknesses_items}</ul>", body_style))
    feedback_block.append(Paragraph("<b>Areas for Development:</b>", h2_style))
    feedback_block.append(Paragraph(f"<ul>{improve_items}</ul>", body_style))
    
    story.append(KeepTogether(feedback_block))
    story.append(Spacer(1, 15))
    
    # Learning Recommendations
    courses_items = "".join([f"<li>{c}</li>" for c in interview.recommended_courses]) if interview.recommended_courses else "<li>General industry prep</li>"
    topics_items = "".join([f"<li>{t}</li>" for t in interview.practice_topics]) if interview.practice_topics else "<li>General software domain studies</li>"
    
    learning_block = []
    learning_block.append(Paragraph("Recommended Development Resources", h1_style))
    learning_block.append(Paragraph("<b>Key Practice Topics:</b>", h2_style))
    learning_block.append(Paragraph(f"<ul>{topics_items}</ul>", body_style))
    learning_block.append(Paragraph("<b>Recommended Training/Courses:</b>", h2_style))
    learning_block.append(Paragraph(f"<ul>{courses_items}</ul>", body_style))
    
    story.append(KeepTogether(learning_block))
    
    # Page break to start Question-by-Question breakdown on page 2 or 3
    story.append(PageBreak())
    
    # Question Breakdown Section
    story.append(Paragraph("Detailed Question-by-Question Breakdown", title_style))
    story.append(Paragraph("Review each question asked during the simulation, along with candidate answers and AI grading metrics.", body_style))
    story.append(Spacer(1, 15))
    
    for idx, q in enumerate(interview.questions):
        question_block = []
        question_block.append(Paragraph(f"Question {idx+1} [{q.category or 'General'}]", h1_style))
        question_block.append(Paragraph(f"<b>Question:</b> {q.question_text}", body_style))
        question_block.append(Spacer(1, 4))
        
        user_ans = q.user_answer or "<i>No response provided.</i>"
        question_block.append(Paragraph(f"<b>Candidate Answer:</b> {user_ans}", body_style))
        question_block.append(Spacer(1, 4))
        
        # Table of individual score indicators
        q_scores_data = [
            [
                Paragraph("Score:", meta_label_style), Paragraph(f"<b>{q.score or 0}/10</b>", meta_val_style),
                Paragraph("Tech Accuracy:", meta_label_style), Paragraph(f"{q.technical_accuracy or 0}/10", meta_val_style)
            ],
            [
                Paragraph("Logical Thinking:", meta_label_style), Paragraph(f"{q.logical_thinking or 0}/10", meta_val_style),
                Paragraph("Communication:", meta_label_style), Paragraph(f"{q.communication_skills or 0}/10", meta_val_style)
            ],
            [
                Paragraph("Confidence:", meta_label_style), Paragraph(f"{q.confidence or 0}/10", meta_val_style),
                Paragraph("Clarity:", meta_label_style), Paragraph(f"{q.clarity or 0}/10", meta_val_style)
            ]
        ]
        q_table = Table(q_scores_data, colWidths=[1.5*inch, 2.0*inch, 1.5*inch, 2.0*inch])
        q_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#e2e8f0')),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
        ]))
        question_block.append(q_table)
        question_block.append(Spacer(1, 8))
        
        # Better sample answer and resources
        if q.better_sample_answer:
            question_block.append(Paragraph("<b>Model Standard Answer:</b>", h2_style))
            question_block.append(Paragraph(q.better_sample_answer, body_style))
            question_block.append(Spacer(1, 4))
        
        # Missing concepts
        if q.missing_concepts:
            concepts = ", ".join(q.missing_concepts)
            question_block.append(Paragraph(f"<b>Missing Concepts identified:</b> {concepts}", body_style))
            question_block.append(Spacer(1, 4))
            
        if q.learning_resources:
            resources = ", ".join(q.learning_resources)
            question_block.append(Paragraph(f"<b>Recommended Study:</b> {resources}", body_style))
            question_block.append(Spacer(1, 8))
            
        question_block.append(Spacer(1, 15))
        
        # Keep each question block together to avoid orphans across pages
        story.append(KeepTogether(question_block))
        
    doc.build(story)
