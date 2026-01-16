import re
from typing import Dict, List

from ..core.models import Question, Answer, Evaluation


class PerceptronEvaluator:
    """
    Evaluator pentru răspunsuri la întrebări Perceptron.
    Acceptă răspunsuri atât în română cât și în engleză.
    """

    def evaluate(self, question: Question, answer: Answer) -> Evaluation:
        """
        Evaluează răspunsul utilizatorului.
        """
        correct = question.correct_answer
        user_text = answer.user_answer.lower()
        
        score = 0.0
        feedback = []
        details = {}

        # Extrage valoarea ieșirii din răspunsul utilizatorului
        user_output = self._extract_output_value(user_text)
        correct_output = correct['output']

        # Verifică dacă valoarea este corectă (cu toleranță pentru rotunjire)
        if user_output is not None:
            # Toleranță pentru erori de rotunjire (±0.05 pentru ReLU/Step, ±0.01 pentru Sigmoid)
            activation_type = correct.get('activation_function', 'relu')
            if activation_type == 'sigmoid':
                tolerance = 0.01
            else:
                tolerance = 0.05
            
            difference = abs(user_output - correct_output)
            
            if difference <= tolerance:
                score = 100.0
                feedback.append(f"✓ Ieșirea corectă: {user_output} (100/100)")
                details['output_correct'] = True
                details['user_output'] = user_output
                details['correct_output'] = correct_output
            else:
                # Scor parțial bazat pe cât de aproape este
                max_diff = max(abs(correct_output * 0.1), 0.5)
                partial_score = max(0, 100 * (1 - difference / max_diff))
                score = max(0, min(100, partial_score))
                
                feedback.append(
                    f"⚠ Ieșirea furnizată ({user_output}) nu este corectă. "
                    f"Răspunsul corect este: {correct_output} ({score:.1f}/100)"
                )
                details['output_correct'] = False
                details['user_output'] = user_output
                details['correct_output'] = correct_output
                details['difference'] = difference
        else:
            # Nu s-a putut identifica o valoare
            score = 0.0
            feedback.append("✗ Nu s-a putut identifica o valoare de ieșire în răspuns. Te rog să furnizezi valoarea numerică. (0/100)")
            details['output_correct'] = False
            details['output_identified'] = False

        # Verifică dacă utilizatorul menționează calculul sau funcția de activare
        calculation_mentioned = self._check_calculation_mentioned(user_text)
        if calculation_mentioned:
            feedback.append("✓ Calculul a fost menționat")
            details['calculation_mentioned'] = True
        else:
            feedback.append("ℹ Calculul nu a fost menționat explicit (nu este obligatoriu)")
            details['calculation_mentioned'] = False

        activation_mentioned = self._check_activation_mentioned(
            user_text, 
            correct.get('activation_name_ro', ''),
            correct.get('activation_name', '')
        )
        if activation_mentioned:
            feedback.append("✓ Funcția de activare a fost menționată")
            details['activation_mentioned'] = True
        else:
            details['activation_mentioned'] = False

        return Evaluation(
            question_id=question.id,
            answer=answer,
            score=round(score, 1),
            feedback=feedback,
            details=details
        )

    def _extract_output_value(self, text: str) -> float:
        """
        Extrage valoarea ieșirii din textul răspunsului.
        Caută pattern-uri precum: output = 5.5, ieșirea este 5.5, etc.
        """
        # Pattern-uri pentru a găsi valoarea ieșirii
        patterns = [
            r'ie[sș]irea?\s*(?:este\s+)?[=:]\s*(-?\d+\.?\d*)',  # ieșirea = 5.5 sau ieșirea este 5.5
            r'output\s*(?:is\s+)?[=:]\s*(-?\d+\.?\d*)',  # output = 5.5 sau output is 5.5
            r'ie[sș]ire\s*[=:]\s*(-?\d+\.?\d*)',  # ieșire: 5.5
            r'rezultat\s*[=:]\s*(-?\d+\.?\d*)',  # rezultat = 5.5
            r'result\s*[=:]\s*(-?\d+\.?\d*)',  # result = 5.5
            r'y\s*[=:]\s*(-?\d+\.?\d*)',  # y = 5.5
            r'\b(-?\d+\.\d{1,4})\b',  # Orice număr cu 1-4 zecimale
            r'\b(-?\d+)\b'  # Orice număr întreg (folosit ca ultimă opțiune)
        ]
        
        # Caută valoarea folosind pattern-uri
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Preferă numerele cu zecimale (sunt mai probabil să fie răspunsul)
                decimal_matches = [m for m in matches if '.' in str(m)]
                if decimal_matches:
                    try:
                        # Preia primul match cu zecimale
                        return float(decimal_matches[0])
                    except (ValueError, IndexError):
                        continue
                else:
                    try:
                        # Altfel preia primul match
                        return float(matches[0])
                    except (ValueError, IndexError):
                        continue
        
        return None

    def _check_calculation_mentioned(self, text: str) -> bool:
        """
        Verifică dacă utilizatorul menționează calculul sumei ponderate sau funcția de activare.
        """
        calculation_keywords = [
            'suma', 'sum', 'ponderată', 'weighted',
            'w_i', 'w * x', 'weight', 'ponder',
            'bias', 'b =', 'activation', 'activare',
            'relu', 'step', 'treaptă', 'sigmoid', 'sigmoidă'
        ]
        
        for keyword in calculation_keywords:
            if keyword in text:
                return True
        
        return False

    def _check_activation_mentioned(self, text: str, activation_name_ro: str, activation_name: str) -> bool:
        """
        Verifică dacă utilizatorul menționează funcția de activare.
        """
        activation_keywords = [
            activation_name_ro.lower(),
            activation_name.lower(),
            'relu', 'step', 'treaptă', 'sigmoid', 'sigmoidă',
            'activation', 'activare', 'funcție', 'function'
        ]
        
        for keyword in activation_keywords:
            if keyword in text:
                return True
        
        return False
