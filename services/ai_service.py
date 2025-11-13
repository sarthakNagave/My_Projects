import os
import json
from openai import OpenAI

class AIService:
    def __init__(self):
        self.client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))
        self.model = "gpt-4o-mini"
    
    def generate_aptitude_questions(self, department, count=60):
        """Generate aptitude MCQs for a specific department"""
        prompt = f"""Generate {count} multiple choice questions for {department} department aptitude test.
        
        Requirements:
        - Mix of logical reasoning, quantitative aptitude, verbal ability, and technical aptitude
        - Difficulty levels: 20 easy, 30 medium, 10 hard
        - Each question must have 4 options (A, B, C, D)
        - Include correct answer and brief explanation
        - Make questions relevant to {department}
        
        Return as JSON array with this structure:
        [
            {{
                "question": "Question text",
                "option_a": "Option A text",
                "option_b": "Option B text",
                "option_c": "Option C text",
                "option_d": "Option D text",
                "correct_answer": "A",
                "explanation": "Brief explanation",
                "difficulty": "easy|medium|hard",
                "topic": "Topic name"
            }}
        ]
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert test creator for engineering students."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            
            # Handle different possible JSON structures
            if isinstance(data, dict) and 'questions' in data:
                return data['questions']
            elif isinstance(data, list):
                return data
            else:
                return []
                
        except Exception as e:
            print(f"Error generating aptitude questions: {e}")
            return []
    
    def evaluate_non_technical_answer(self, question, answer, max_score=25):
        """Evaluate a non-technical descriptive answer"""
        prompt = f"""Evaluate this engineering student's answer:
        
        Question: {question}
        Answer: {answer}
        
        Evaluate based on:
        1. Clarity (0-{max_score/4}): How clear and well-structured is the answer?
        2. Accuracy (0-{max_score/4}): How technically accurate is the content?
        3. Relevance (0-{max_score/4}): How relevant to the question?
        4. Engineering Depth (0-{max_score/4}): How well does it demonstrate engineering knowledge?
        
        Return JSON:
        {{
            "clarity_score": float,
            "accuracy_score": float,
            "relevance_score": float,
            "engineering_score": float,
            "total_score": float,
            "feedback": "Detailed constructive feedback"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert engineering professor evaluating student answers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"Error evaluating answer: {e}")
            return {
                "clarity_score": 0,
                "accuracy_score": 0,
                "relevance_score": 0,
                "engineering_score": 0,
                "total_score": 0,
                "feedback": "Error in evaluation"
            }
    
    def generate_hr_questions(self, count=10):
        """Generate HR interview questions"""
        prompt = f"""Generate {count} HR interview questions for engineering students.
        
        Include mix of:
        - Behavioral questions (Tell me about a time...)
        - Situational questions (What would you do if...)
        - General questions (Why should we hire you?)
        - Strength/weakness questions
        - Career goal questions
        
        Return JSON array:
        [
            {{
                "question": "Question text",
                "category": "behavioral|situational|general|strength_weakness|career"
            }}
        ]
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert HR interviewer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            
            if isinstance(data, dict) and 'questions' in data:
                return data['questions']
            elif isinstance(data, list):
                return data
            else:
                return []
                
        except Exception as e:
            print(f"Error generating HR questions: {e}")
            return []
    
    def evaluate_hr_answer(self, question, answer):
        """Evaluate HR interview answer"""
        prompt = f"""Evaluate this HR interview answer:
        
        Question: {question}
        Answer: {answer}
        
        Evaluate based on:
        1. Communication (0-25): Clarity, articulation, grammar
        2. Confidence (0-25): Assertiveness, conviction in response
        3. Clarity (0-25): Structure, coherence, logical flow
        4. Relevance (0-25): How well it answers the question
        
        Return JSON:
        {{
            "communication_score": float,
            "confidence_score": float,
            "clarity_score": float,
            "relevance_score": float,
            "total_score": float,
            "feedback": "Constructive feedback"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert HR interviewer evaluating candidate responses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"Error evaluating HR answer: {e}")
            return {
                "communication_score": 0,
                "confidence_score": 0,
                "clarity_score": 0,
                "relevance_score": 0,
                "total_score": 0,
                "feedback": "Error in evaluation"
            }
    
    def generate_study_recommendations(self, student_performance):
        """Generate personalized study recommendations"""
        prompt = f"""Based on this student's performance, provide personalized study recommendations:
        
        Performance Data:
        {json.dumps(student_performance, indent=2)}
        
        Provide:
        1. Weak areas identified
        2. Specific topics to focus on
        3. Study resources recommendations
        4. Practice suggestions
        5. Timeline for improvement
        
        Return JSON with structured recommendations.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert academic advisor."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return {}
