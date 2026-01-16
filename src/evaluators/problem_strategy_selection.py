import re
from typing import Dict, List

from ..core.models import Question, Answer, Evaluation


class ProblemStrategySelectionEvaluator:
    """
    Evaluator pentru răspunsuri la întrebări despre selectarea strategiei de rezolvare.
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

        # Extrage strategia din răspunsul utilizatorului
        user_strategy = self._extract_strategy(user_text, question.data['available_strategies'])
        correct_strategy = correct['strategy'].lower()
        correct_strategy_ro = correct.get('strategy_ro', correct_strategy).lower()

        # Verifică dacă strategia este corectă
        if user_strategy:
            # Compară strategia identificată cu răspunsul corect
            user_strategy_lower = user_strategy.lower()
            
            # Verifică dacă strategia utilizatorului se potrivește cu răspunsul corect
            if (user_strategy_lower == correct_strategy or 
                user_strategy_lower == correct_strategy_ro or
                self._strategy_match(user_strategy_lower, correct_strategy) or
                self._strategy_match(user_strategy_lower, correct_strategy_ro)):
                score = 100.0
                feedback.append(f"✓ Strategia corectă a fost identificată: {user_strategy} (100/100)")
                details['strategy_correct'] = True
            else:
                # Strategia este greșită, dar verificăm dacă există o justificare bună
                score = 0.0
                feedback.append(f"✗ Strategia identificată '{user_strategy}' nu este corectă. Răspunsul corect este: {correct['strategy']} (0/100)")
                details['strategy_correct'] = False
                details['user_strategy'] = user_strategy
                details['correct_strategy'] = correct['strategy']
        else:
            # Nu s-a putut identifica o strategie clară
            score = 0.0
            feedback.append("✗ Nu s-a putut identifica o strategie clară în răspuns. Te rog să menționezi explicit strategia. (0/100)")
            details['strategy_correct'] = False
            details['strategy_identified'] = False

        # Verifică dacă există o justificare în răspuns
        reasoning_present = self._check_reasoning_present(user_text)
        if reasoning_present:
            feedback.append("✓ Justificarea a fost furnizată")
            details['reasoning_present'] = True
        else:
            feedback.append("⚠ Justificarea lipsește sau este incompletă")
            details['reasoning_present'] = False

        # Verifică dacă justificarea menționează concepte relevante
        relevant_concepts = self._check_relevant_concepts(
            user_text, 
            question.data['problem'],
            correct_strategy
        )
        
        if relevant_concepts['found']:
            feedback.append(f"✓ Concepte relevante menționate: {', '.join(relevant_concepts['concepts'])}")
            details['relevant_concepts'] = relevant_concepts['concepts']
        else:
            feedback.append("ℹ Conceptele relevante nu au fost menționate explicit")
            details['relevant_concepts'] = []

        return Evaluation(
            question_id=question.id,
            answer=answer,
            score=round(score, 1),
            feedback=feedback,
            details=details
        )

    def _extract_strategy(self, text: str, available_strategies: List[str]) -> str:
        """
        Extrage strategia din textul răspunsului.
        Caută potriviri cu strategiile disponibile.
        """
        # Normalizează strategiile disponibile pentru căutare
        strategy_patterns = {}
        for strategy in available_strategies:
            # Creează pattern-uri pentru fiecare strategie
            strategy_lower = strategy.lower()
            # Extrage cuvintele cheie din numele strategiei
            keywords = re.findall(r'\b\w+\b', strategy_lower)
            
            # Creează pattern-uri flexibile
            patterns = [
                re.escape(strategy_lower),  # Nume complet
                '|'.join(keywords[:2]),  # Primele două cuvinte
            ]
            
            # Adaugă și variante comune
            if 'backtracking' in strategy_lower:
                patterns.append(r'backtrack')
            if 'csp' in strategy_lower or 'constraint' in strategy_lower:
                patterns.append(r'\bcsp\b')
                patterns.append(r'constraint')
            if 'divide' in strategy_lower and 'conquer' in strategy_lower:
                patterns.append(r'divide.*conquer')
            if 'dynamic' in strategy_lower and 'programming' in strategy_lower:
                patterns.append(r'dynamic.*programming')
            if 'greedy' in strategy_lower:
                patterns.append(r'greedy')
            if 'local' in strategy_lower and 'search' in strategy_lower:
                patterns.append(r'local.*search')
            if 'genetic' in strategy_lower:
                patterns.append(r'genetic')
            if 'heuristic' in strategy_lower:
                patterns.append(r'heuristic')
            if 'simulated' in strategy_lower and 'annealing' in strategy_lower:
                patterns.append(r'simulated.*annealing')
            
            strategy_patterns[strategy] = patterns

        # Caută potriviri în text
        best_match = None
        best_score = 0
        
        for strategy, patterns in strategy_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    # Scor bazat pe numărul de potriviri și lungimea pattern-ului
                    score = len(matches) * len(pattern)
                    if score > best_score:
                        best_score = score
                        best_match = strategy
        
        return best_match

    def _strategy_match(self, user_strategy: str, correct_strategy: str) -> bool:
        """
        Verifică dacă strategia utilizatorului se potrivește cu strategia corectă.
        """
        # Normalizează
        user = user_strategy.lower().strip()
        correct = correct_strategy.lower().strip()
        
        # Verifică potrivire exactă
        if user == correct:
            return True
        
        # Verifică dacă strategia utilizatorului conține cuvintele cheie din strategia corectă
        correct_words = set(re.findall(r'\b\w+\b', correct))
        user_words = set(re.findall(r'\b\w+\b', user))
        
        # Dacă majoritatea cuvintelor cheie sunt prezente
        if len(correct_words) > 0:
            overlap = len(correct_words.intersection(user_words))
            if overlap >= len(correct_words) * 0.7:  # 70% overlap
                return True
        
        # Verifică variante comune
        variants = {
            'backtracking': ['backtrack', 'back tracking'],
            'csp': ['constraint satisfaction', 'constraint satisfaction problem'],
            'divide and conquer': ['divide & conquer', 'divide-conquer', 'd&c'],
            'dynamic programming': ['dp', 'dynamic prog'],
            'greedy': ['greedy algorithm'],
            'local search': ['local search algorithm'],
            'genetic algorithm': ['genetic', 'ga'],
            'heuristic search': ['heuristic', 'warnsdorff'],
            'simulated annealing': ['sa', 'simulated annealing algorithm']
        }
        
        for key, values in variants.items():
            if key in correct:
                for variant in values:
                    if variant in user:
                        return True
        
        return False

    def _check_reasoning_present(self, text: str) -> bool:
        """
        Verifică dacă există o justificare în răspuns.
        """
        # Cuvinte cheie care indică o justificare
        reasoning_keywords = [
            'because', 'deoarece', 'pentru că', 'pentru ca',
            'reason', 'motiv', 'justificare', 'justify',
            'explain', 'explica', 'why', 'de ce',
            'appropriate', 'potrivit', 'suitable', 'adecvat',
            'best', 'cel mai bun', 'optimal', 'optim',
            'ideal', 'ideală', 'suitable', 'adecvat'
        ]
        
        # Verifică dacă există cuvinte cheie de justificare
        for keyword in reasoning_keywords:
            if keyword in text:
                # Verifică dacă există și un context (cel puțin 20 de caractere după cuvântul cheie)
                pattern = rf'{re.escape(keyword)}.{{20,}}'
                if re.search(pattern, text, re.IGNORECASE):
                    return True
        
        return False

    def _check_relevant_concepts(self, text: str, problem: str, strategy: str) -> Dict:
        """
        Verifică dacă răspunsul menționează concepte relevante pentru problemă și strategie.
        """
        concepts_found = []
        
        # Concepte specifice pentru fiecare problemă
        problem_concepts = {
            'n_queens': ['queen', 'regin', 'attack', 'atac', 'constraint', 'constrângere', 'board', 'tablă'],
            'generalized_hanoi': ['recursive', 'recursiv', 'divide', 'subproblem', 'subproblemă', 'tower', 'turn'],
            'graph_coloring': ['node', 'nod', 'edge', 'muchie', 'color', 'culoare', 'adjacent', 'adiacent', 'constraint', 'constrângere'],
            'knights_tour': ['knight', 'cal', 'tour', 'tur', 'path', 'cale', 'visit', 'vizit', 'exhaustive', 'exhaustiv']
        }
        
        # Concepte specifice pentru fiecare strategie
        strategy_concepts = {
            'backtracking': ['backtrack', 'undo', 'anulare', 'state', 'stare', 'explore', 'explorare', 'search', 'căutare'],
            'csp': ['variable', 'variabilă', 'domain', 'domeniu', 'constraint', 'constrângere', 'assignment', 'asignare'],
            'divide and conquer': ['divide', 'conquer', 'subproblem', 'subproblemă', 'recursive', 'recursiv', 'merge', 'combinare'],
            'dynamic programming': ['memoization', 'memoizare', 'overlapping', 'suprapunere', 'subproblem', 'subproblemă', 'optimal', 'optim'],
            'greedy': ['greedy', 'local', 'optimal', 'optim', 'choice', 'alegere'],
            'local search': ['local', 'neighbor', 'vecin', 'improve', 'îmbunătățire', 'hill', 'deal'],
            'genetic algorithm': ['genetic', 'population', 'populație', 'mutation', 'mutație', 'crossover', 'încrucișare'],
            'heuristic search': ['heuristic', 'euristic', 'warnsdorff', 'rule', 'regulă'],
            'simulated annealing': ['annealing', 'temperatură', 'temperature', 'cooling', 'răcire']
        }
        
        # Verifică conceptele problemei
        if problem in problem_concepts:
            for concept in problem_concepts[problem]:
                if concept in text:
                    concepts_found.append(concept)
        
        # Verifică conceptele strategiei
        strategy_lower = strategy.lower()
        for strat_key, concepts in strategy_concepts.items():
            if strat_key in strategy_lower:
                for concept in concepts:
                    if concept in text:
                        concepts_found.append(concept)
        
        return {
            'found': len(concepts_found) > 0,
            'concepts': list(set(concepts_found))  # Elimină duplicatele
        }
