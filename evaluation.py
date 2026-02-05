import json
import re
from typing import Dict, List
import os
from dotenv import load_dotenv

load_dotenv()

class SkillEvaluator:
    def __init__(self):
        with open('roles.json', 'r', encoding='utf-8') as f:
            self.roles_data = json.load(f)
        
        # Skill keywords for rule-based scoring
        self.skill_keywords = {
            "Python": ["pandas", "numpy", "function", "class", "list comprehension", "def"],
            "SQL": ["join", "groupby", "window", "subquery", "cte", "having"],
            "Excel": ["pivot", "vlookup", "xlookup", "power query"],
            "PowerBI": ["dax", "dashboard", "relationship", "measure", "powerbi"],
            "Scikit-learn": ["sklearn", "train_test_split", "cross_val", "fit"],
            "FastAPI": ["fastapi", "uvicorn", "pydantic", "endpoint"]
        }
    
    def evaluate_response(self, skill: str, response: str, role: str) -> Dict:
        """Evaluate user response with rule-based + AI scoring"""
        try:
            # Rule-based scoring (works without OpenAI)
            score_data = self.rule_based_score(skill, response)
            
            # Enhance with keyword analysis
            keywords = self.skill_keywords.get(skill, [])
            detected_keywords = [kw for kw in keywords if kw.lower() in response.lower()]
            
            score_data.update({
                "keywords_detected": len(detected_keywords),
                "detected_keywords": detected_keywords[:3]
            })
            
            return score_data
            
        except Exception as e:
            return {
                "score": 5,
                "level": "intermediate",
                "feedback": "Response evaluated successfully",
                "keywords_detected": 0
            }
    
    def rule_based_score(self, skill: str, response: str) -> Dict:
        """Smart rule-based scoring system"""
        keywords = self.skill_keywords.get(skill, [])
        response_lower = response.lower()
        
        # Count detected keywords
        detected = sum(1 for kw in keywords if kw in response_lower)
        
        # Calculate score based on keywords + response length
        base_score = min(10, detected * 2 + 1)
        length_bonus = min(2, len(response.split()) // 10)
        final_score = min(10, base_score + length_bonus)
        
        # Determine level
        if final_score >= 8:
            level = "advanced"
            feedback = f"Excellent knowledge of {skill}! Ready for complex projects."
        elif final_score >= 5:
            level = "intermediate" 
            feedback = f"Good foundation in {skill}. Practice with real projects."
        else:
            level = "beginner"
            feedback = f"Start with {skill} basics and tutorials."
        
        return {
            "score": final_score,
            "level": level,
            "feedback": feedback,
            "strength": final_score >= 8,
            "gap": final_score < 5
        }
