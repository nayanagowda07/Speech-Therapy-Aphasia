"""
Improved feedback generation system for speech therapy
"""

from typing import Dict, List, Tuple
import difflib

class FeedbackGenerator:
    def __init__(self):
        self.phoneme_errors = {}
        self.common_mistakes = {
            'en': {
                'th': ['d', 't', 's'],
                'r': ['w', 'l'],
                'l': ['w', 'r'],
                's': ['th', 'z'],
                'z': ['s', 'th'],
                'sh': ['s', 'ch'],
                'ch': ['sh', 'j'],
                'j': ['ch', 'y'],
                'ng': ['n', 'g'],
            },
            'hi': {
                'ड': ['द', 'त'],
                'ठ': ['त', 'ड'],
                'ख': ['क', 'ग'],
                'घ': ['ग', 'ख'],
            },
            'kn': {
                'ಠ': ['ತ', 'ಡ'],
                'ಖ': ['ಕ', 'ಗ'],
                'ಘ': ['ಗ', 'ಖ'],
            }
        }
    
    def calculate_accuracy(self, target: str, transcription: str) -> float:
        """
        Calculate accuracy between target and transcription
        """
        if not target or not transcription:
            return 0.0
        
        target_lower = target.lower().strip()
        trans_lower = transcription.lower().strip()
        
        # Exact match
        if target_lower == trans_lower:
            return 100.0
        
        # Use sequence matcher for partial matches
        matcher = difflib.SequenceMatcher(None, target_lower, trans_lower)
        ratio = matcher.ratio()
        
        accuracy = ratio * 100
        return min(100.0, max(0.0, accuracy))
    
    def identify_errors(self, target: str, transcription: str, language: str = "en") -> List[str]:
        """
        Identify specific pronunciation errors and return as list of strings
        """
        error_list = []
        
        target_words = target.lower().split()
        trans_words = transcription.lower().split() if transcription else []
        
        # Find missing and extra words
        for word in target_words:
            if word not in trans_words:
                error_list.append(f"Missing word: '{word}'")
        
        for word in trans_words:
            if word not in target_words:
                error_list.append(f"Extra word: '{word}'")
        
        # Find wrong words
        for t_word, tr_word in zip(target_words, trans_words):
            if t_word != tr_word:
                error_list.append(f"Wrong word: expected '{t_word}' but got '{tr_word}'")
        
        return error_list
    
    def generate_feedback(self, target: str, transcription: str, accuracy: float, language: str = "en") -> str:
        """
        Generate detailed feedback message
        """
        if accuracy >= 90:
            feedback = "🎉 Excellent! Your pronunciation is very clear and accurate."
        elif accuracy >= 75:
            feedback = "👍 Good job! Your pronunciation is mostly correct. "
            if transcription:
                feedback += "Keep practicing to improve further."
            else:
                feedback += "Try speaking a bit clearer."
        elif accuracy >= 50:
            feedback = "📝 You're on the right track! "
            if not transcription:
                feedback += "Please speak louder and clearer."
            else:
                feedback += f"You said '{transcription}' but the target was '{target}'. Try again."
        else:
            feedback = "🔄 Let's try again! "
            if not transcription:
                feedback += "Make sure to speak clearly into the microphone."
            else:
                feedback += f"The target word is '{target}'. Listen carefully and try again."
        
        return feedback
    
    def get_practice_suggestions(self, error_list: List[str], language: str = "en") -> List[str]:
        """
        Get suggestions for practice
        """
        suggestions = []
        
        if error_list:
            suggestions.append("Practice speaking slowly and clearly")
            suggestions.append("Listen to the target word before speaking")
            suggestions.append("Record yourself and compare with the target")
        else:
            suggestions.append("Keep practicing to maintain accuracy")
            suggestions.append("Try more difficult sentences")
            suggestions.append("Practice different word combinations")
        
        return suggestions[:3]
    
    def get_strengths(self, target: str, transcription: str, language: str = "en") -> List[str]:
        """
        Identify what was done well
        """
        strengths = []
        
        if not transcription:
            return ["Keep trying - you'll get it!"]
        
        target_words = target.lower().split()
        trans_words = transcription.lower().split()
        
        # Find correct words
        correct_words = [w for w in trans_words if w in target_words]
        
        if correct_words:
            strengths.append(f"You correctly pronounced: {', '.join(correct_words[:3])}")
        
        if len(transcription) > 0:
            strengths.append("Good effort - you're making progress!")
        
        return strengths if strengths else ["Keep practicing!"]

# Global instance
_feedback_gen = None

def get_feedback_generator():
    """Get or create feedback generator instance"""
    global _feedback_gen
    if _feedback_gen is None:
        _feedback_gen = FeedbackGenerator()
    return _feedback_gen

def generate_complete_feedback(target: str, transcription: str, language: str = "en") -> Dict:
    """
    Generate complete feedback package
    """
    gen = get_feedback_generator()
    
    accuracy = gen.calculate_accuracy(target, transcription)
    error_list = gen.identify_errors(target, transcription, language)
    feedback = gen.generate_feedback(target, transcription, accuracy, language)
    suggestions = gen.get_practice_suggestions(error_list, language)
    strengths = gen.get_strengths(target, transcription, language)
    
    return {
        "accuracy": accuracy,
        "feedback": feedback,
        "suggestions": suggestions,
        "strengths": strengths,
        "detailed_errors": error_list,
        "transcription": transcription if transcription else "[Not recognized]"
    }
