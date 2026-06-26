import json
from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    gemini_api_key = db.Column(db.String(256), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    resumes = db.relationship('Resume', backref='user', lazy=True, cascade="all, delete-orphan")
    interviews = db.relationship('Interview', backref='user', lazy=True, cascade="all, delete-orphan")
    coding_submissions = db.relationship('CodingSubmission', backref='user', lazy=True, cascade="all, delete-orphan")
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Resume(db.Model):
    __tablename__ = 'resumes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    extracted_text = db.Column(db.Text, nullable=True)
    
    # JSON strings
    skills_json = db.Column(db.Text, default='[]')
    experience_json = db.Column(db.Text, default='[]')
    education_json = db.Column(db.Text, default='[]')
    projects_json = db.Column(db.Text, default='[]')
    missing_skills_json = db.Column(db.Text, default='[]')
    ats_score = db.Column(db.Integer, default=0)
    recommended_roles_json = db.Column(db.Text, default='[]')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Properties for list extraction
    @property
    def skills(self):
        return json.loads(self.skills_json or '[]')
    @skills.setter
    def skills(self, value):
        self.skills_json = json.dumps(value)
        
    @property
    def experience(self):
        return json.loads(self.experience_json or '[]')
    @experience.setter
    def experience(self, value):
        self.experience_json = json.dumps(value)

    @property
    def education(self):
        return json.loads(self.education_json or '[]')
    @education.setter
    def education(self, value):
        self.education_json = json.dumps(value)

    @property
    def projects(self):
        return json.loads(self.projects_json or '[]')
    @projects.setter
    def projects(self, value):
        self.projects_json = json.dumps(value)

    @property
    def missing_skills(self):
        return json.loads(self.missing_skills_json or '[]')
    @missing_skills.setter
    def missing_skills(self, value):
        self.missing_skills_json = json.dumps(value)

    @property
    def recommended_roles(self):
        return json.loads(self.recommended_roles_json or '[]')
    @recommended_roles.setter
    def recommended_roles(self, value):
        self.recommended_roles_json = json.dumps(value)


class Interview(db.Model):
    __tablename__ = 'interviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    interview_type = db.Column(db.String(100), nullable=False)      # HR, Technical, behavioral etc.
    experience_level = db.Column(db.String(50), nullable=False)     # Fresher, 1-3, 3-5, 5+
    difficulty = db.Column(db.String(50), nullable=False)           # Easy, Medium, Hard
    domain = db.Column(db.String(100), nullable=False)              # Python, Java, etc.
    total_questions = db.Column(db.Integer, default=5)
    status = db.Column(db.String(50), default='Setup')              # Setup, In Progress, Completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Overall Feedback Scores
    overall_score = db.Column(db.Float, nullable=True)
    technical_score = db.Column(db.Float, nullable=True)
    hr_score = db.Column(db.Float, nullable=True)
    communication_score = db.Column(db.Float, nullable=True)
    confidence_score = db.Column(db.Float, nullable=True)
    problem_solving_score = db.Column(db.Float, nullable=True)
    behavioral_score = db.Column(db.Float, nullable=True)
    professionalism_score = db.Column(db.Float, nullable=True)
    readiness_score = db.Column(db.Integer, nullable=True)          # 0-100
    
    recommended_job_level = db.Column(db.String(100), nullable=True)
    result_summary = db.Column(db.String(100), nullable=True)       # Excellent, Good, Average, Needs Improvement
    ai_summary = db.Column(db.Text, nullable=True)
    
    # JSON arrays
    strengths_json = db.Column(db.Text, default='[]')
    weaknesses_json = db.Column(db.Text, default='[]')
    areas_to_improve_json = db.Column(db.Text, default='[]')
    recommended_courses_json = db.Column(db.Text, default='[]')
    practice_topics_json = db.Column(db.Text, default='[]')
    
    # Relationships
    questions = db.relationship('InterviewQuestion', backref='interview', lazy=True, cascade="all, delete-orphan")

    @property
    def strengths(self):
        return json.loads(self.strengths_json or '[]')
    @strengths.setter
    def strengths(self, value):
        self.strengths_json = json.dumps(value)

    @property
    def weaknesses(self):
        return json.loads(self.weaknesses_json or '[]')
    @weaknesses.setter
    def weaknesses(self, value):
        self.weaknesses_json = json.dumps(value)

    @property
    def areas_to_improve(self):
        return json.loads(self.areas_to_improve_json or '[]')
    @areas_to_improve.setter
    def areas_to_improve(self, value):
        self.areas_to_improve_json = json.dumps(value)

    @property
    def recommended_courses(self):
        return json.loads(self.recommended_courses_json or '[]')
    @recommended_courses.setter
    def recommended_courses(self, value):
        self.recommended_courses_json = json.dumps(value)

    @property
    def practice_topics(self):
        return json.loads(self.practice_topics_json or '[]')
    @practice_topics.setter
    def practice_topics(self, value):
        self.practice_topics_json = json.dumps(value)


class InterviewQuestion(db.Model):
    __tablename__ = 'interview_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey('interviews.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=True)              # Technical, HR, Behavioral, System Design
    user_answer = db.Column(db.Text, nullable=True)
    difficulty_level = db.Column(db.String(50), nullable=True)
    
    score = db.Column(db.Integer, nullable=True)                     # 0-10
    technical_accuracy = db.Column(db.Integer, nullable=True)
    logical_thinking = db.Column(db.Integer, nullable=True)
    communication_skills = db.Column(db.Integer, nullable=True)
    confidence = db.Column(db.Integer, nullable=True)
    clarity = db.Column(db.Integer, nullable=True)
    completeness = db.Column(db.Integer, nullable=True)
    problem_solving = db.Column(db.Integer, nullable=True)
    professionalism = db.Column(db.Integer, nullable=True)
    
    strengths_json = db.Column(db.Text, default='[]')
    weaknesses_json = db.Column(db.Text, default='[]')
    missing_concepts_json = db.Column(db.Text, default='[]')
    correct_answer = db.Column(db.Text, nullable=True)
    better_sample_answer = db.Column(db.Text, nullable=True)
    learning_resources_json = db.Column(db.Text, default='[]')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def strengths(self):
        return json.loads(self.strengths_json or '[]')
    @strengths.setter
    def strengths(self, value):
        self.strengths_json = json.dumps(value)

    @property
    def weaknesses(self):
        return json.loads(self.weaknesses_json or '[]')
    @weaknesses.setter
    def weaknesses(self, value):
        self.weaknesses_json = json.dumps(value)

    @property
    def missing_concepts(self):
        return json.loads(self.missing_concepts_json or '[]')
    @missing_concepts.setter
    def missing_concepts(self, value):
        self.missing_concepts_json = json.dumps(value)

    @property
    def learning_resources(self):
        return json.loads(self.learning_resources_json or '[]')
    @learning_resources.setter
    def learning_resources(self, value):
        self.learning_resources_json = json.dumps(value)


class CodingChallenge(db.Model):
    __tablename__ = 'coding_challenges'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(50), nullable=False)           # Easy, Medium, Hard
    category = db.Column(db.String(100), nullable=False)           # Arrays, DP, Strings
    starter_code = db.Column(db.Text, nullable=False)
    solution = db.Column(db.Text, nullable=True)
    test_cases_json = db.Column(db.Text, default='[]')              # JSON input/output
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    submissions = db.relationship('CodingSubmission', backref='challenge', lazy=True, cascade="all, delete-orphan")

    @property
    def test_cases(self):
        return json.loads(self.test_cases_json or '[]')
    @test_cases.setter
    def test_cases(self, value):
        self.test_cases_json = json.dumps(value)


class CodingSubmission(db.Model):
    __tablename__ = 'coding_submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    challenge_id = db.Column(db.Integer, db.ForeignKey('coding_challenges.id'), nullable=False)
    submitted_code = db.Column(db.Text, nullable=False)
    execution_output = db.Column(db.Text, nullable=True)
    passed_test_cases = db.Column(db.Integer, default=0)
    total_test_cases = db.Column(db.Integer, default=0)
    score = db.Column(db.Integer, default=0)                         # 0-100
    time_complexity = db.Column(db.String(50), nullable=True)
    space_complexity = db.Column(db.String(50), nullable=True)
    code_review = db.Column(db.Text, nullable=True)
    optimization_tips = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
