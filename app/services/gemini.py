import os
import json
import logging
import google.generativeai as genai

logger = logging.getLogger(__name__)

class GeminiService:
    @staticmethod
    def _get_model(api_key=None, model_name='gemini-1.5-flash'):
        """Helper to configure and fetch model instance"""
        key = api_key or os.environ.get('GEMINI_API_KEY')
        if not key:
            raise ValueError("Gemini API Key is missing. Please set GEMINI_API_KEY in your environment or profile settings.")
        
        genai.configure(api_key=key)
        return genai.GenerativeModel(model_name)

    @classmethod
    def analyze_resume(cls, resume_text, api_key=None):
        """Analyzes resume text and extracts profile details along with ATS scores and recommendations."""
        try:
            model = cls._get_model(api_key)
            prompt = f"""
            Analyze the following resume content. Extract the skills, experience history, education history, and projects.
            Calculate an overall ATS (Applicant Tracking System) Score (0 to 100) based on standard industry formats, phrasing, and structure.
            Provide recommendations for suitable job roles and list any missing/recommended skills that would boost their ATS score for those roles.
            
            Format your response STRICTLY as a JSON object with the following schema:
            {{
                "skills": ["Skill1", "Skill2", ...],
                "experience": [
                    {{"title": "Job Title", "company": "Company", "duration": "Duration (e.g. 2021 - 2023)", "description": "Key duties"}}
                ],
                "education": [
                    {{"degree": "Degree (e.g. B.S. Computer Science)", "school": "University", "year": "Graduation Year"}}
                ],
                "projects": [
                    {{"title": "Project Title", "description": "Short summary of technical details"}}
                ],
                "missing_skills": ["MissingSkill1", "MissingSkill2", ...],
                "ats_score": 85,
                "recommended_roles": ["Role1", "Role2", ...]
            }}

            Resume Content:
            {resume_text}
            """
            
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error analyzing resume: {e}")
            # Safe mock/fallback response
            return {
                "skills": ["Error: Parsing Failed"],
                "experience": [{"title": "Unavailable", "company": "Unavailable", "duration": "N/A", "description": str(e)}],
                "education": [{"degree": "Unavailable", "school": "N/A", "year": "N/A"}],
                "projects": [],
                "missing_skills": [],
                "ats_score": 0,
                "recommended_roles": []
            }

    @classmethod
    def generate_question(cls, domain, difficulty, experience_level, interview_type, history, api_key=None):
        """
        Generates the next question in an interview session, considering setup and past conversation history.
        `history` is a list of dicts: [{'question': '...', 'answer': '...', 'score': 0-10}]
        """
        try:
            model = cls._get_model(api_key)
            
            history_text = ""
            if history:
                history_text = "\nHere is the history of the current interview so far:\n"
                for idx, item in enumerate(history):
                    history_text += f"Q{idx+1}: {item['question']}\nA{idx+1}: {item['answer']}\nScore (0-10): {item.get('score', 'Unscored')}\n\n"

            prompt = f"""
            You are a highly experienced human interviewer conducting a mock interview.
            
            Interview Settings:
            - Domain: {domain}
            - Difficulty Level: {difficulty}
            - Candidate Experience: {experience_level}
            - Interview Type: {interview_type} (e.g. HR, Technical, Behavioral, Managerial, Aptitude, Mixed)
            
            Your Guidelines:
            - Ask EXACTLY ONE question.
            - Wait for the user's response (do not answer the question yourself!).
            - Never show scores or immediate evaluation to the user in this step.
            - Maintain a natural, conversational flow.
            - If history exists, review the candidate's answers. You can ask a follow-up question, drill deeper into their weak answers, or adjust difficulty. If they performed well, make the next question slightly more advanced.
            - Question categories can include: Technical concepts, HR/Scenario, Coding logic, System Design (highly recommended for experience level 3-5 Years or 5+ Years), or Behavioral.
            
            Format your response STRICTLY as a JSON object with the following schema:
            {{
                "question": "The text of the interview question.",
                "category": "The question category (e.g. 'Technical', 'HR', 'System Design', 'Behavioral', 'Coding Concepts')"
            }}
            
            {history_text}
            Generate the next question.
            """
            
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error generating question: {e}")
            return {
                "question": f"What are your core engineering principles when developing applications in {domain}?",
                "category": "Technical"
            }

    @classmethod
    def evaluate_answer(cls, question, answer, api_key=None):
        """Evaluates a single answer during the mock interview session."""
        try:
            model = cls._get_model(api_key)
            prompt = f"""
            You are an expert AI interviewer grading a candidate's answer to a specific question.
            
            Question: {question}
            Candidate's Answer: {answer}
            
            Evaluate the answer out of 10 for each of the following criteria:
            1. Technical Accuracy (validity of technical facts, patterns, syntaxes)
            2. Logical Thinking (structured details, step-by-step logic)
            3. Communication Skills (phrasing, articulation, professionalism)
            4. Confidence (assertive wording, minimal uncertainty phrasing)
            5. Clarity (comprehensible, straightforward)
            6. Completeness (fully addresses all parts of the question)
            7. Problem Solving (handling constraints, edge cases)
            8. Professionalism (tone, alignment with business environment)
            
            Also, provide strengths of the answer, weaknesses, any missing core concepts, the correct factual answer structure, and a premium "better sample answer" showing how a top-tier candidate would answer it. Finally, recommend 2-3 links or names of learning resources.
            
            Format your response STRICTLY as a JSON object with the following schema:
            {{
                "score": 8, // Integer average overall score (0 to 10)
                "technical_accuracy": 8,
                "logical_thinking": 8,
                "communication_skills": 8,
                "confidence": 8,
                "clarity": 8,
                "completeness": 8,
                "problem_solving": 8,
                "professionalism": 8,
                "strengths": ["list strength 1", "list strength 2"],
                "weaknesses": ["list weakness 1", "list weakness 2"],
                "missing_concepts": ["concept 1", "concept 2"],
                "correct_answer": "Summary of what the correct factual answer entails.",
                "better_sample_answer": "A perfect response showing high competence.",
                "learning_resources": ["Resource 1 (e.g. MDN docs)", "Resource 2 (e.g. GeeksforGeeks tutorial)"]
            }}
            """
            
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error evaluating answer: {e}")
            return {
                "score": 5,
                "technical_accuracy": 5,
                "logical_thinking": 5,
                "communication_skills": 5,
                "confidence": 5,
                "clarity": 5,
                "completeness": 5,
                "problem_solving": 5,
                "professionalism": 5,
                "strengths": ["Submitted answer logged"],
                "weaknesses": ["System failed to calculate AI feedback: " + str(e)],
                "missing_concepts": [],
                "correct_answer": "N/A",
                "better_sample_answer": "N/A",
                "learning_resources": []
            }

    @classmethod
    def generate_overall_report(cls, interview_type, domain, experience_level, qa_list, api_key=None):
        """Generates the overall summary, aggregate scores, and course recommendations for the final report."""
        try:
            model = cls._get_model(api_key)
            
            qa_summary = ""
            for idx, item in enumerate(qa_list):
                qa_summary += f"Q{idx+1}: {item['question']}\nA{idx+1}: {item['answer']}\nAI Score: {item['score']}/10\n"
            
            prompt = f"""
            You are a lead recruiting consultant compiling a final feedback dossier on a candidate who just completed a mock interview.
            
            Interview Details:
            - Type: {interview_type}
            - Domain: {domain}
            - Target Level: {experience_level}
            
            List of questions, answers, and scores:
            {qa_summary}
            
            Evaluate overall candidate metrics based on these transcripts. Detail:
            1. An overall readiness rating percentage (0-100) representing how ready they are for a real industry interview.
            2. Recommended Job Level fit (e.g., Junior Developer, Mid-Level Engineer, Tech Lead).
            3. Final Result class (Excellent, Good, Average, Needs Improvement).
            4. A written AI Executive Summary of their performance.
            5. Aggregated lists of Strengths, Weaknesses, and Areas to Improve.
            6. Top recommended courses (at least 3) and practice topics to close gaps.
            
            Format your response STRICTLY as a JSON object with the following schema:
            {{
                "readiness_score": 85,
                "recommended_job_level": "Mid-Level Engineer",
                "result_summary": "Good",
                "ai_summary": "Detailed overall assessment of the candidate...",
                "strengths": ["Strength 1", "Strength 2"],
                "weaknesses": ["Weakness 1", "Weakness 2"],
                "areas_to_improve": ["Improvement 1", "Improvement 2"],
                "recommended_courses": ["Course Title on Platform", "Course Title 2"],
                "practice_topics": ["Topic A", "Topic B"]
            }}
            """
            
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error compiling overall report: {e}")
            return {
                "readiness_score": 50,
                "recommended_job_level": "Associate",
                "result_summary": "Average",
                "ai_summary": f"Could not compute summary due to error: {e}",
                "strengths": ["Completed session"],
                "weaknesses": ["AI service connection interrupted"],
                "areas_to_improve": ["Retry interview"],
                "recommended_courses": ["System Design Basics"],
                "practice_topics": ["General Coding Principles"]
            }

    @classmethod
    def review_code(cls, challenge_title, challenge_desc, code, runtime_output, api_key=None):
        """Performs structural review, complexity analysis, and optimization suggestions on code submissions."""
        try:
            model = cls._get_model(api_key)
            prompt = f"""
            You are a principal staff engineer conducting a coding round code review.
            
            Coding Challenge: {challenge_title}
            Description: {challenge_desc}
            
            User's Submitted Python Code:
            ```python
            {code}
            ```
            
            Local Execution Sandbox Output (if any):
            {runtime_output}
            
            Please perform a comprehensive review of this code. Calculate a quality score (0 to 100).
            Analyze:
            1. Time Complexity (e.g. O(N^2), O(N log N))
            2. Space Complexity (e.g. O(1), O(N))
            3. AI Code Review (detailed text covering readability, idiomatic syntax, bug safety)
            4. Optimization suggestions (how to make it faster or consume less memory)
            
            Format your response STRICTLY as a JSON object with the following schema:
            {{
                "score": 85,
                "time_complexity": "O(N)",
                "space_complexity": "O(1)",
                "code_review": "Detailed evaluation notes...",
                "optimization_tips": "Suggestions to improve time/space efficiency..."
            }}
            """
            
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error reviewing code: {e}")
            return {
                "score": 50,
                "time_complexity": "Unknown",
                "space_complexity": "Unknown",
                "code_review": f"Review execution encountered an error: {e}",
                "optimization_tips": "Ensure valid Python syntax."
            }

    @classmethod
    def generate_chat_response(cls, history, message, api_key=None):
        """General AI chatbot assistant response generator."""
        try:
            model = cls._get_model(api_key)
            
            # Construct history context
            chat_context = ""
            for item in history[-10:]: # Lookback last 10 messages
                role = "User" if item['is_user'] else "Assistant"
                chat_context += f"{role}: {item['message']}\n"
            
            prompt = f"""
            You are an expert AI Interview Assistant. Your goal is to help candidates succeed in their interviews, write great code, solve design questions, build standard resumes, and understand DSA.
            
            Guidelines:
            - Provide clear, professional, yet friendly assistance.
            - Use markdown (e.g., bolding, bullet points, and code formatting syntax) for code snippets or tables.
            - Answer the candidate's query comprehensively.
            
            Previous Conversation Context:
            {chat_context}
            User Query: {message}
            Assistant response:
            """
            
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            return f"I'm sorry, I'm having trouble connecting to my brain right now. Error details: {str(e)}"
            
    @classmethod
    def hr_question_generator(cls, category, api_key=None):
        """Generates a realistic HR question based on category (Tell me about yourself, Conflict resolution, etc.)"""
        try:
            model = cls._get_model(api_key)
            prompt = f"Generate one realistic and challenging HR interview question on the theme of '{category}'. Act as an experienced recruiter. Output ONLY the question text in your response, no wrappers."
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating HR question: {e}")
            return f"Can you tell me about a time when you had a conflict with a team member and how you resolved it?"
            
    @classmethod
    def evaluate_hr_answer(cls, question, answer, api_key=None):
        """Evaluates a single HR answer and returns constructive feedback."""
        try:
            model = cls._get_model(api_key)
            prompt = f"""
            Grade this HR interview answer.
            Question: {question}
            Answer: {answer}
            
            Evaluate and return a JSON structure:
            {{
                "score": 8, // out of 10
                "strengths": ["Strengths of answer..."],
                "weaknesses": ["Weaknesses/gaps..."],
                "better_answer": "Provide a better version of how to structure this answer using STAR method if applicable."
            }}
            """
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error evaluating HR answer: {e}")
            return {
                "score": 5,
                "strengths": ["Answer logged"],
                "weaknesses": ["Unable to calculate AI review: " + str(e)],
                "better_answer": "Try structure using Situation, Task, Action, and Result."
            }

    @classmethod
    def generate_tech_mcq_or_theory(cls, domain, api_key=None):
        """Generates a list of domain-specific technical questions (MCQ, scenario, theory)."""
        try:
            model = cls._get_model(api_key)
            prompt = f"""
            Create 3 technical evaluation questions for the domain: {domain}.
            Ensure they represent a mix of:
            - Question 1: A Multiple Choice Question (MCQ) with 4 options (A, B, C, D) and a clear correct option.
            - Question 2: A scenario-based system-level question.
            - Question 3: A coding/debugging theory question.
            
            Return the output STRICTLY as a JSON array of 3 questions with the following schema:
            [
                {{
                    "type": "mcq",
                    "question": "Question text?",
                    "options": ["A) Opt1", "B) Opt2", "C) Opt3", "D) Opt4"],
                    "correct_option": "A",
                    "explanation": "Why this is correct."
                }},
                {{
                    "type": "scenario",
                    "question": "Scenario description, what would you do?",
                    "key_aspects": ["Aspect 1 to cover", "Aspect 2 to cover"],
                    "ideal_approach": "Detailed ideal approach explanation."
                }},
                {{
                    "type": "theory",
                    "question": "What is the difference between X and Y?",
                    "key_concepts": ["Concept 1", "Concept 2"],
                    "ideal_answer": "Factual correct answer detail."
                }}
            ]
            """
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Error generating tech quiz: {e}")
            return [
                {
                    "type": "mcq",
                    "question": f"Which of the following is true in {domain}?",
                    "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
                    "correct_option": "A",
                    "explanation": "Fallback option explanations."
                }
            ]
