import re
from typing import Dict, List

from ..core.models import Question, Answer, Evaluation


class QLearningEvaluator:
    """
    Evaluator pentru răspunsuri la întrebări Q-Learning.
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

        # Extrage valoarea Q nouă din răspunsul utilizatorului
        user_q_new = self._extract_q_value(user_text)
        correct_q_new = correct['q_new']

        # Verifică dacă valoarea este corectă (cu toleranță pentru rotunjire)
        if user_q_new is not None:
            # Toleranță pentru erori de rotunjire (±0.05)
            tolerance = 0.05
            difference = abs(user_q_new - correct_q_new)
            
            if difference <= tolerance:
                score = 100.0
                feedback.append(f"✓ Valoarea Q corectă: {user_q_new} (100/100)")
                details['q_correct'] = True
                details['user_q'] = user_q_new
                details['correct_q'] = correct_q_new
            else:
                # Scor parțial bazat pe cât de aproape este
                # Dacă diferența este mică (< 1.0), dă puncte parțiale
                max_diff = max(abs(correct_q_new * 0.1), 1.0)
                partial_score = max(0, 100 * (1 - difference / max_diff))
                score = max(0, min(100, partial_score))
                
                feedback.append(
                    f"⚠ Valoarea Q furnizată ({user_q_new}) nu este corectă. "
                    f"Răspunsul corect este: {correct_q_new} ({score:.1f}/100)"
                )
                details['q_correct'] = False
                details['user_q'] = user_q_new
                details['correct_q'] = correct_q_new
                details['difference'] = difference
        else:
            # Nu s-a putut identifica o valoare
            score = 0.0
            feedback.append("✗ Nu s-a putut identifica o valoare Q în răspuns. Te rog să furnizezi valoarea numerică. (0/100)")
            details['q_correct'] = False
            details['q_identified'] = False

        # Verifică dacă utilizatorul menționează formula sau calculul
        formula_mentioned = self._check_formula_mentioned(user_text)
        if formula_mentioned:
            feedback.append("✓ Formula sau calculul au fost menționate")
            details['formula_mentioned'] = True
        else:
            feedback.append("ℹ Formula sau calculul nu au fost menționate explicit (nu este obligatoriu)")
            details['formula_mentioned'] = False

        # Verifică dacă utilizatorul menționează parametrii (α, γ, r)
        params_mentioned = self._check_parameters_mentioned(user_text)
        if params_mentioned['found']:
            feedback.append(f"✓ Parametrii menționați: {', '.join(params_mentioned['params'])}")
            details['parameters_mentioned'] = params_mentioned['params']
        else:
            details['parameters_mentioned'] = []

        return Evaluation(
            question_id=question.id,
            answer=answer,
            score=round(score, 1),
            feedback=feedback,
            details=details
        )

    def _extract_q_value(self, text: str) -> float:
        """
        Extrage valoarea Q din textul răspunsului.
        Caută pattern-uri precum: Q = 5.5, Q(s,a) = 5.5, noua valoare este 5.5, etc.
        """
        # Pattern-uri pentru a găsi valoarea Q
        patterns = [
            r'q\s*[=:]\s*(-?\d+\.?\d*)',  # Q = 5.5 sau Q: 5.5
            r'q\([^)]+\)\s*[=:]\s*(-?\d+\.?\d*)',  # Q(s,a) = 5.5
            r'noua\s+valoare\s+(?:este\s+)?(-?\d+\.?\d*)',  # noua valoare este 5.5
            r'new\s+value\s+(?:is\s+)?(-?\d+\.?\d*)',  # new value is 5.5
            r'updated\s+value\s+(?:is\s+)?(-?\d+\.?\d*)',  # updated value is 5.5
            r'valoarea\s+actualizată\s+(?:este\s+)?(-?\d+\.?\d*)',  # valoarea actualizată este 5.5
            r'(?:rezultat|result)\s*[=:]\s*(-?\d+\.?\d*)',  # rezultat = 5.5
            r'\b(-?\d+\.\d{1,2})\b',  # Orice număr cu 1-2 zecimale
            r'\b(-?\d+)\b'  # Orice număr întreg (folosit ca ultimă opțiune)
        ]
        
        # Caută valoarea folosind pattern-uri
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Preferă numerele cu zecimale pentru Q-Learning (sunt mai probabil să fie răspunsul)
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

    def _check_formula_mentioned(self, text: str) -> bool:
        """
        Verifică dacă utilizatorul menționează formula Q-Learning sau calculul.
        """
        formula_keywords = [
            'q-learning', 'q learning', 'formula', 'formulă',
            'actualizare', 'update', 'calculation', 'calcul',
            'alpha', 'α', 'gamma', 'γ', 'reward', 'recompensa',
            'r + γ', 'r + gamma', 'r + α', 'r + alpha'
        ]
        
        for keyword in formula_keywords:
            if keyword in text:
                return True
        
        return False

    def _check_parameters_mentioned(self, text: str) -> Dict:
        """
        Verifică dacă utilizatorul menționează parametrii algoritmului.
        """
        params_found = []
        
        # Verifică α (alpha)
        if 'alpha' in text or 'α' in text or 'rată de învățare' in text or 'learning rate' in text:
            params_found.append('α (alpha)')
        
        # Verifică γ (gamma)
        if 'gamma' in text or 'γ' in text or 'discount' in text or 'factor de discount' in text:
            params_found.append('γ (gamma)')
        
        # Verifică r (reward)
        if 'reward' in text or 'recompensa' in text or ' r = ' in text or ' r:' in text:
            params_found.append('r (reward)')
        
        return {
            'found': len(params_found) > 0,
            'params': params_found
        }
