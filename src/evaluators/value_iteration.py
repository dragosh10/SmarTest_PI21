import re
from typing import Dict, List

from ..core.models import Question, Answer, Evaluation


class ValueIterationEvaluator:
    """
    Evaluator pentru răspunsuri la întrebări Value Iteration.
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

        # Extrage valoarea utilității din răspunsul utilizatorului
        user_utility = self._extract_utility_value(user_text)
        correct_utility = correct['utility']

        # Verifică dacă valoarea este corectă (cu toleranță pentru erori de rotunjire)
        if user_utility is not None:
            # Toleranță pentru erori de rotunjire (±0.05)
            tolerance = 0.05
            
            difference = abs(user_utility - correct_utility)
            
            if difference <= tolerance:
                score = 100.0
                feedback.append(f"✓ Utilitatea corectă: {user_utility} (100/100)")
                details['utility_correct'] = True
                details['user_utility'] = user_utility
                details['correct_utility'] = correct_utility
            else:
                # Scor parțial bazat pe cât de aproape este
                max_diff = max(abs(correct_utility * 0.1), 0.5)
                partial_score = max(0, 100 * (1 - difference / max_diff))
                score = max(0, min(100, partial_score))
                
                feedback.append(
                    f"⚠ Utilitatea furnizată ({user_utility}) nu este corectă. "
                    f"Răspunsul corect este: {correct_utility} ({score:.1f}/100)"
                )
                details['utility_correct'] = False
                details['user_utility'] = user_utility
                details['correct_utility'] = correct_utility
                details['difference'] = difference
        else:
            # Nu s-a putut identifica o valoare
            score = 0.0
            feedback.append("✗ Nu s-a putut identifica o valoare de utilitate în răspuns. Te rog să furnizezi valoarea numerică. (0/100)")
            details['utility_correct'] = False
            details['utility_identified'] = False

        # Verifică dacă utilizatorul menționează calculul sau formula
        calculation_mentioned = self._check_calculation_mentioned(user_text)
        if calculation_mentioned:
            feedback.append("✓ Calculul sau formula au fost menționate")
            details['calculation_mentioned'] = True
        else:
            feedback.append("ℹ Calculul nu a fost menționat explicit (nu este obligatoriu)")
            details['calculation_mentioned'] = False

        action_mentioned = self._check_action_mentioned(user_text, correct.get('max_action', ''))
        if action_mentioned:
            feedback.append("✓ Acțiunea optimă a fost menționată")
            details['action_mentioned'] = True
        else:
            details['action_mentioned'] = False

        return Evaluation(
            question_id=question.id,
            answer=answer,
            score=round(score, 1),
            feedback=feedback,
            details=details
        )

    def _extract_utility_value(self, text: str) -> float:
        """
        Extrage valoarea utilității din textul răspunsului.
        Caută pattern-uri precum: U(s) = 5.5, utilitatea este 5.5, etc.
        """
        # Pattern-uri pentru a găsi valoarea utilității
        patterns = [
            r'u\s*\(\s*s\s*\)\s*[=:]\s*(-?\d+\.?\d*)',  # U(s) = 5.5
            r'utilitate[aă]?\s*(?:este\s+)?[=:]\s*(-?\d+\.?\d*)',  # utilitatea = 5.5
            r'utility\s*(?:is\s+)?[=:]\s*(-?\d+\.?\d*)',  # utility = 5.5
            r'u\s*[=:]\s*(-?\d+\.?\d*)',  # U = 5.5
            r'u\s*\([^)]*\)\s*[=:]\s*(-?\d+\.?\d*)',  # U(...) = 5.5
            r'\b(-?\d+\.\d{1,3})\b',  # Orice număr cu 1-3 zecimale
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
        Verifică dacă utilizatorul menționează calculul sau formula Value Iteration.
        """
        calculation_keywords = [
            'bellman', 'value iteration', 'iterație',
            'formula', 'formula', 'calcul',
            'r(s)', 'gamma', 'γ', 'max',
            'transiție', 'transition', 't(s',
            'așteptat', 'expected', 'suma', 'sum'
        ]
        
        for keyword in calculation_keywords:
            if keyword in text:
                return True
        
        return False

    def _check_action_mentioned(self, text: str, max_action: str) -> bool:
        """
        Verifică dacă utilizatorul menționează acțiunea optimă.
        """
        if not max_action:
            return False
        
        # Caută referințe la acțiuni
        action_patterns = [
            r'a[₁1]\s*',
            r'a[₂2]\s*',
            r'action\s*1',
            r'action\s*2',
            r'acțiune\s*1',
            r'acțiune\s*2'
        ]
        
        for pattern in action_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
