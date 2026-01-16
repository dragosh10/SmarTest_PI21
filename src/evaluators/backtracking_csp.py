import re
from typing import Dict, List, Tuple

from ..core.models import Question, Answer, Evaluation


class BacktrackingCSPEvaluator:
    """
    Evaluator pentru răspunsuri la probleme CSP/Backtracking.
    Verifică dacă asignarea variabilelor rămase este corectă.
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

        # Extrage asignarea din răspunsul utilizatorului
        user_assignment = self._extract_assignment(user_text, question.data['variables'])
        correct_assignment = correct['assignment']

        # Verifică dacă toate variabilele sunt prezente
        all_vars_present = self._check_all_variables_present(
            user_assignment, question.data['variables']
        )
        
        if not all_vars_present:
            score = 0.0
            feedback.append("✗ Nu toate variabilele au fost asignate (0/100)")
            details['all_vars_present'] = False
        else:
            # Verifică corectitudinea asignării
            correct_count = 0
            total_vars = len(question.data['variables'])
            
            for var in question.data['variables']:
                if var in user_assignment and var in correct_assignment:
                    if user_assignment[var] == correct_assignment[var]:
                        correct_count += 1
            
            # Scorul este proporțional cu numărul de variabile corecte
            score = (correct_count / total_vars) * 100
            
            if correct_count == total_vars:
                feedback.append(f"✓ Toate variabilele sunt asignate corect ({correct_count}/{total_vars}) (100/100)")
            else:
                feedback.append(f"⚠ Doar {correct_count}/{total_vars} variabile sunt asignate corect ({score:.1f}/100)")
            
            details['correct_count'] = correct_count
            details['total_vars'] = total_vars
            details['all_vars_present'] = True

        # Verifică dacă utilizatorul menționează optimizarea
        optimization_mentioned = self._check_optimization_mentioned(
            user_text, question.data['optimization']
        )
        
        if optimization_mentioned:
            feedback.append("✓ Optimizarea a fost menționată în răspuns")
        else:
            feedback.append("ℹ Optimizarea nu a fost menționată (nu este obligatoriu)")

        return Evaluation(
            question_id=question.id,
            answer=answer,
            score=round(score, 1),
            feedback=feedback,
            details=details
        )

    def _extract_assignment(self, text: str, variables: List[str]) -> Dict[str, int]:
        """
        Extrage asignarea variabilelor din text.
        Caută pattern-uri precum: X1 = 2, X1=2, X1: 2, etc.
        """
        assignment = {}
        
        # Normalizează numele variabilelor pentru căutare
        var_patterns = {}
        for var in variables:
            var_lower = var.lower()
            var_patterns[var] = [
                rf'\b{re.escape(var)}\s*[=:]\s*(\d+)',
                rf'\b{re.escape(var_lower)}\s*[=:]\s*(\d+)',
                rf'{re.escape(var)}\s*=\s*(\d+)',
                rf'{re.escape(var_lower)}\s*=\s*(\d+)',
            ]
        
        # Caută asignări în text
        for var in variables:
            for pattern in var_patterns[var]:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    try:
                        value = int(match.group(1))
                        assignment[var] = value
                        break
                    except (ValueError, IndexError):
                        continue
        
        # Caută și pattern-uri de tipul "X1, X2, X3 = 1, 2, 3"
        list_pattern = r'([Xx]\d+(?:\s*,\s*[Xx]\d+)*)\s*[=:]\s*(\d+(?:\s*,\s*\d+)*)'
        list_match = re.search(list_pattern, text)
        if list_match:
            vars_str = list_match.group(1)
            values_str = list_match.group(2)
            
            vars_list = [v.strip() for v in vars_str.split(',')]
            values_list = [int(v.strip()) for v in values_str.split(',')]
            
            if len(vars_list) == len(values_list):
                for var_str, value in zip(vars_list, values_list):
                    # Găsește variabila corespunzătoare (case-insensitive)
                    for var in variables:
                        if var.lower() == var_str.lower():
                            assignment[var] = value
                            break
        
        return assignment

    def _check_all_variables_present(
        self, 
        assignment: Dict[str, int], 
        variables: List[str]
    ) -> bool:
        """Verifică dacă toate variabilele sunt prezente în asignare."""
        return all(var in assignment for var in variables)

    def _check_optimization_mentioned(self, text: str, optimization: str) -> bool:
        """Verifică dacă utilizatorul menționează optimizarea în răspuns."""
        opt_keywords = {
            'FC': ['forward checking', 'fc', 'forward check'],
            'MRV': ['mrv', 'minimum remaining values', 'min remaining'],
            'AC-3': ['ac-3', 'ac3', 'arc consistency', 'arc consistency-3']
        }
        
        keywords = opt_keywords.get(optimization, [])
        return any(keyword.lower() in text for keyword in keywords)
