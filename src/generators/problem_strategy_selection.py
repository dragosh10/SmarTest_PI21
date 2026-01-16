import random
from typing import Dict, List, Any
import uuid

from ..core.models import Question, QuestionType


class ProblemStrategySelectionGenerator:
    """
    Generator pentru întrebări despre selectarea strategiei de rezolvare.
    Generează întrebări despre probleme precum: n-queens, generalized Hanoi, 
    graph coloring, knight's tour și cere utilizatorului să identifice cea mai 
    potrivită strategie de rezolvare dintre cele menționate la curs.
    """

    def __init__(self):
        # Probleme disponibile
        self.problems = {
            'n_queens': {
                'name': 'N-Queens',
                'name_ro': 'Problema reginelor',
                'description': 'Plasarea a N regine pe o tablă de șah de N×N astfel încât să nu se atace',
                'description_ro': 'Plasarea a N regine pe o tablă de șah de N×N astfel încât să nu se atace',
                'strategies': ['Backtracking', 'Constraint Satisfaction Problem (CSP)', 'Local Search', 'Genetic Algorithm'],
                'correct_strategy': 'Backtracking',
                'correct_strategy_ro': 'Backtracking',
                'reasoning': 'N-Queens este o problemă clasică de backtracking. Fiecare regină trebuie plasată pe o poziție validă, iar dacă nu există o soluție parțială, algoritmul face backtrack pentru a încerca alte opțiuni.',
                'reasoning_ro': 'N-Queens este o problemă clasică de backtracking. Fiecare regină trebuie plasată pe o poziție validă, iar dacă nu există o soluție parțială, algoritmul face backtrack pentru a încerca alte opțiuni.'
            },
            'generalized_hanoi': {
                'name': 'Generalized Hanoi',
                'name_ro': 'Turnurile din Hanoi generalizate',
                'description': 'Mutarea unui set de discuri de diferite dimensiuni de pe un turn pe altul, respectând regulile',
                'description_ro': 'Mutarea unui set de discuri de diferite dimensiuni de pe un turn pe altul, respectând regulile',
                'strategies': ['Divide and Conquer', 'Dynamic Programming', 'Greedy Algorithm', 'Backtracking'],
                'correct_strategy': 'Divide and Conquer',
                'correct_strategy_ro': 'Divide and Conquer',
                'reasoning': 'Problema Turnurilor din Hanoi are o structură recursivă naturală: pentru a muta n discuri, mutăm n-1 discuri, apoi mutăm discul mare, apoi mutăm din nou n-1 discuri. Aceasta este o abordare clasică Divide and Conquer.',
                'reasoning_ro': 'Problema Turnurilor din Hanoi are o structură recursivă naturală: pentru a muta n discuri, mutăm n-1 discuri, apoi mutăm discul mare, apoi mutăm din nou n-1 discuri. Aceasta este o abordare clasică Divide and Conquer.'
            },
            'graph_coloring': {
                'name': 'Graph Coloring',
                'name_ro': 'Colorarea grafului',
                'description': 'Atribuirea de culori nodurilor unui graf astfel încât două noduri adiacente să nu aibă aceeași culoare',
                'description_ro': 'Atribuirea de culori nodurilor unui graf astfel încât două noduri adiacente să nu aibă aceeași culoare',
                'strategies': ['Constraint Satisfaction Problem (CSP)', 'Greedy Algorithm', 'Backtracking', 'Local Search'],
                'correct_strategy': 'Constraint Satisfaction Problem (CSP)',
                'correct_strategy_ro': 'Constraint Satisfaction Problem (CSP)',
                'reasoning': 'Graph Coloring este o problemă clasică CSP: nodurile sunt variabile, culorile sunt domeniile, iar muchiile reprezintă constrângeri (două noduri adiacente nu pot avea aceeași culoare).',
                'reasoning_ro': 'Colorarea grafului este o problemă clasică CSP: nodurile sunt variabile, culorile sunt domeniile, iar muchiile reprezintă constrângeri (două noduri adiacente nu pot avea aceeași culoare).'
            },
            'knights_tour': {
                'name': "Knight's Tour",
                'name_ro': 'Turul calului',
                'description': 'Găsirea unei secvențe de mutări ale unui cal pe o tablă de șah astfel încât să viziteze fiecare pătrat exact o dată',
                'description_ro': 'Găsirea unei secvențe de mutări ale unui cal pe o tablă de șah astfel încât să viziteze fiecare pătrat exact o dată',
                'strategies': ['Backtracking', 'Heuristic Search (Warnsdorff)', 'Genetic Algorithm', 'Simulated Annealing'],
                'correct_strategy': 'Backtracking',
                'correct_strategy_ro': 'Backtracking',
                'reasoning': "Knight's Tour este o problemă de căutare exhaustivă unde trebuie să explorăm toate posibilitățile. Backtracking este ideal pentru că putem reveni la stări anterioare când o cale nu duce la soluție.",
                'reasoning_ro': "Turul calului este o problemă de căutare exhaustivă unde trebuie să explorăm toate posibilitățile. Backtracking este ideal pentru că putem reveni la stări anterioare când o cale nu duce la soluție."
            }
        }

        # Strategii disponibile (pentru varietate)
        self.all_strategies = [
            'Backtracking',
            'Constraint Satisfaction Problem (CSP)',
            'Divide and Conquer',
            'Dynamic Programming',
            'Greedy Algorithm',
            'Local Search',
            'Genetic Algorithm',
            'Heuristic Search (Warnsdorff)',
            'Simulated Annealing'
        ]

    def generate(self, difficulty: str = "medium") -> Question:
        """
        Generează o întrebare despre selectarea strategiei de rezolvare.
        """
        # Alege o problemă aleatoriu
        problem_key = random.choice(list(self.problems.keys()))
        problem = self.problems[problem_key]

        # Generează o instanță a problemei (pentru varietate)
        instance = self._generate_instance(problem_key, difficulty)

        # Formatează întrebarea
        question_text_ro = (
            f"Pentru problema identificată '{problem['name_ro']}' ({problem['name']}) "
            f"și instanța prezentată mai jos:\n\n"
            f"{instance}\n\n"
            f"Care este cea mai potrivită strategie de rezolvare, dintre cele menționate la curs?\n\n"
            f"Strategii disponibile:\n"
        )
        
        question_text_en = (
            f"For the identified problem '{problem['name']}' ({problem['name_ro']}) "
            f"and the instance presented below:\n\n"
            f"{instance}\n\n"
            f"What is the most appropriate solving strategy, from those mentioned in the course?\n\n"
            f"Available strategies:\n"
        )

        # Adaugă strategiile disponibile
        for i, strategy in enumerate(problem['strategies'], 1):
            question_text_ro += f"{i}. {strategy}\n"
            question_text_en += f"{i}. {strategy}\n"

        question_text_ro += "\nJustifică-ți răspunsul explicând de ce această strategie este cea mai potrivită."
        question_text_en += "\nJustify your answer by explaining why this strategy is the most appropriate."

        # Răspuns corect
        correct_answer = {
            'strategy': problem['correct_strategy'],
            'strategy_ro': problem['correct_strategy_ro'],
            'reasoning': problem['reasoning'],
            'reasoning_ro': problem['reasoning_ro'],
            'problem': problem_key,
            'problem_name': problem['name'],
            'problem_name_ro': problem['name_ro']
        }

        question = Question(
            id=str(uuid.uuid4()),
            type=QuestionType.PROBLEM_STRATEGY_SELECTION,
            text=question_text_ro,  # Textul principal în română
            data={
                'problem': problem_key,
                'problem_name': problem['name'],
                'problem_name_ro': problem['name_ro'],
                'problem_description': problem['description'],
                'problem_description_ro': problem['description_ro'],
                'instance': instance,
                'available_strategies': problem['strategies'],
                'question_text_en': question_text_en  # Textul în engleză pentru referință
            },
            correct_answer=correct_answer,
            difficulty=difficulty,
            based_on_example=None
        )

        return question

    def _generate_instance(self, problem_key: str, difficulty: str) -> str:
        """
        Generează o instanță a problemei pentru a face întrebarea mai concretă.
        """
        if problem_key == 'n_queens':
            n = random.randint(4, 8) if difficulty == 'easy' else random.randint(6, 10) if difficulty == 'medium' else random.randint(8, 12)
            return f"Instanță: Tablă de șah de {n}×{n}, trebuie plasate {n} regine.\n" \
                   f"Instance: {n}×{n} chess board, {n} queens must be placed."
        
        elif problem_key == 'generalized_hanoi':
            n = random.randint(3, 5) if difficulty == 'easy' else random.randint(4, 6) if difficulty == 'medium' else random.randint(5, 8)
            return f"Instanță: {n} discuri de dimensiuni diferite pe 3 turnuri.\n" \
                   f"Instance: {n} disks of different sizes on 3 towers."
        
        elif problem_key == 'graph_coloring':
            nodes = random.randint(4, 6) if difficulty == 'easy' else random.randint(5, 8) if difficulty == 'medium' else random.randint(6, 10)
            colors = random.randint(2, 3) if difficulty == 'easy' else random.randint(3, 4) if difficulty == 'medium' else random.randint(3, 5)
            return f"Instanță: Graf cu {nodes} noduri, trebuie colorat cu maximum {colors} culori.\n" \
                   f"Instance: Graph with {nodes} nodes, must be colored with at most {colors} colors."
        
        elif problem_key == 'knights_tour':
            size = random.randint(5, 6) if difficulty == 'easy' else random.randint(6, 7) if difficulty == 'medium' else random.randint(7, 8)
            return f"Instanță: Tablă de șah de {size}×{size}, calul trebuie să viziteze toate pătratele exact o dată.\n" \
                   f"Instance: {size}×{size} chess board, the knight must visit all squares exactly once."
        
        return "Instanță generică / Generic instance"
