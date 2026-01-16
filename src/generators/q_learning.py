import random
from typing import Dict, List, Any
import uuid

from ..core.models import Question, QuestionType


class QLearningGenerator:
    """
    Generator pentru întrebări despre algoritmul Q-Learning.
    Generează întrebări despre actualizarea valorilor Q folosind formula:
    Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s', a') - Q(s,a)]
    """

    def __init__(self):
        # Range-uri pentru parametri în funcție de dificultate
        self.difficulty_params = {
            'easy': {
                'alpha_range': [0.1, 0.3, 0.5],
                'gamma_range': [0.7, 0.8, 0.9],
                'reward_range': (5, 20),
                'q_current_range': (0, 10),
                'q_next_max_range': (5, 25)
            },
            'medium': {
                'alpha_range': [0.1, 0.2, 0.3, 0.4, 0.5],
                'gamma_range': [0.8, 0.85, 0.9, 0.95],
                'reward_range': (-5, 25),
                'q_current_range': (-5, 15),
                'q_next_max_range': (0, 30)
            },
            'hard': {
                'alpha_range': [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5],
                'gamma_range': [0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.99],
                'reward_range': (-10, 30),
                'q_current_range': (-10, 20),
                'q_next_max_range': (-5, 40)
            }
        }

    def generate(self, difficulty: str = "medium") -> Question:
        """
        Generează o întrebare Q-Learning despre actualizarea valorilor Q.
        """
        params = self.difficulty_params.get(difficulty, self.difficulty_params['medium'])
        
        # Selectează parametri aleator
        alpha = random.choice(params['alpha_range'])
        gamma = random.choice(params['gamma_range'])
        r = random.randint(params['reward_range'][0], params['reward_range'][1])
        q_current = random.randint(params['q_current_range'][0], params['q_current_range'][1])
        q_next_max = random.randint(params['q_next_max_range'][0], params['q_next_max_range'][1])
        
        # Calculează răspunsul corect folosind formula Q-Learning
        # Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s', a') - Q(s,a)]
        q_new = q_current + alpha * (r + gamma * q_next_max - q_current)
        q_new = round(q_new, 2)  # Rotunjire la 2 zecimale
        
        # Formatează întrebarea
        question_text_ro = (
            f"Un agent folosește algoritmul Q-Learning cu o rată de învățare α = {alpha} "
            f"și un factor de discount γ = {gamma}.\n\n"
            f"Starea curentă este s, agentul alege acțiunea a, primește recompensa r = {r} "
            f"și ajunge în starea s'.\n\n"
            f"Știind valorile curente Q(s, a) = {q_current} și estimările pentru starea următoare "
            f"max(Q(s', a')) = {q_next_max}, care va fi noua valoare actualizată pentru Q(s, a)?"
        )
        
        question_text_en = (
            f"An agent uses the Q-Learning algorithm with a learning rate α = {alpha} "
            f"and a discount factor γ = {gamma}.\n\n"
            f"The current state is s, the agent chooses action a, receives reward r = {r} "
            f"and reaches state s'.\n\n"
            f"Given the current values Q(s, a) = {q_current} and the estimates for the next state "
            f"max(Q(s', a')) = {q_next_max}, what will be the new updated value for Q(s, a)?"
        )
        
        # Răspuns corect
        correct_answer = {
            'q_new': q_new,
            'calculation': f"{q_current} + {alpha} * [{r} + {gamma} * {q_next_max} - {q_current}] = {q_new}",
            'calculation_ro': f"{q_current} + {alpha} * [{r} + {gamma} * {q_next_max} - {q_current}] = {q_new}",
            'explanation': (
                f"Folosind formula Q-Learning: Q(s,a) = Q(s,a) + α[r + γ max(Q(s', a')) - Q(s,a)], "
                f"obținem: Q(s,a) = {q_current} + {alpha} * [{r} + {gamma} * {q_next_max} - {q_current}] = {q_new}."
            ),
            'explanation_ro': (
                f"Folosind formula Q-Learning: Q(s,a) = Q(s,a) + α[r + γ max(Q(s', a')) - Q(s,a)], "
                f"obținem: Q(s,a) = {q_current} + {alpha} * [{r} + {gamma} * {q_next_max} - {q_current}] = {q_new}."
            ),
            'explanation_en': (
                f"Using the Q-Learning formula: Q(s,a) = Q(s,a) + α[r + γ max(Q(s', a')) - Q(s,a)], "
                f"we get: Q(s,a) = {q_current} + {alpha} * [{r} + {gamma} * {q_next_max} - {q_current}] = {q_new}."
            )
        }
        
        question = Question(
            id=str(uuid.uuid4()),
            type=QuestionType.Q_LEARNING,
            text=question_text_ro,
            data={
                'alpha': alpha,
                'gamma': gamma,
                'reward': r,
                'q_current': q_current,
                'q_next_max': q_next_max,
                'question_text_en': question_text_en
            },
            correct_answer=correct_answer,
            difficulty=difficulty,
            based_on_example=None
        )
        
        return question
