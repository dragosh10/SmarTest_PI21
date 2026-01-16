import random
from typing import Dict, List, Any
import uuid

from ..core.models import Question, QuestionType


class ValueIterationGenerator:
    """
    Generator pentru întrebări despre Value Iteration în MDP (Markov Decision Process).
    Generează întrebări despre calcularea utilității unei stări folosind algoritmul Value Iteration.
    Formula: U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s')
    """

    def __init__(self):
        pass

    def generate(self, difficulty: str = "medium") -> Question:
        """
        Generează o întrebare Value Iteration despre calcularea utilității unei stări.
        """
        # Alege parametrii în funcție de dificultate
        if difficulty == 'easy':
            num_neighbors = 2
            gamma = 0.9
            reward_range = (-0.1, 0.1)
        elif difficulty == 'hard':
            num_neighbors = random.randint(4, 6)
            gamma = round(random.uniform(0.8, 0.95), 2)
            reward_range = (-0.1, 0.1)
        else:  # medium
            num_neighbors = 3
            gamma = 0.9
            reward_range = (-0.1, 0.1)
        
        # Generează recompensa
        reward = round(random.uniform(reward_range[0], reward_range[1]), 2)
        
        # Generează stările vecine și utilitățile lor
        neighbors = []
        for i in range(num_neighbors):
            neighbor_name = f"s{i+1}"
            utility = round(random.uniform(-1, 1), 2)
            neighbors.append({
                'state': neighbor_name,
                'utility': utility
            })
        
        # Generează două acțiuni (a1 și a2) cu probabilitățile de tranziție
        actions = []
        
        for action_idx in range(2):
            action_name = f"a{action_idx+1}"
            transitions = []
            
            # Pentru fiecare acțiune, generez probabilități de tranziție către stările vecine
            # Probabilitățile trebuie să sumeze 1.0
            probs = []
            remaining = 1.0
            
            for i in range(num_neighbors):
                if i == num_neighbors - 1:
                    # Ultima probabilitate primește restul
                    prob = remaining
                else:
                    # Distribuie aleator probabilitățile
                    prob = round(random.uniform(0, remaining * 0.8), 2)
                    remaining -= prob
                probs.append(prob)
            
            # Asigură că suma este exact 1.0
            total = sum(probs)
            if abs(total - 1.0) > 0.01:
                # Normalizează dacă suma nu este exactă
                probs = [p / total for p in probs]
            
            for i, neighbor in enumerate(neighbors):
                transitions.append({
                    'next_state': neighbor['state'],
                    'probability': round(probs[i], 2)
                })
            
            actions.append({
                'action': action_name,
                'transitions': transitions
            })
        
        # Calculează utilitatea pentru fiecare acțiune
        action_utilities = []
        for action in actions:
            expected_utility = 0.0
            for trans in action['transitions']:
                # Găsește utilitatea stării următoare
                neighbor = next((n for n in neighbors if n['state'] == trans['next_state']), None)
                if neighbor:
                    expected_utility += trans['probability'] * neighbor['utility']
            action_utilities.append(expected_utility)
        
        # Alege acțiunea cu utilitatea maximă
        max_utility = max(action_utilities)
        
        # Calculează U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s')
        new_utility = reward + gamma * max_utility
        
        # Formatează întrebarea
        reward_str = f"{reward:.2f}" if reward >= 0 else f"{reward:.2f}"
        gamma_str = f"{gamma:.2f}" if gamma != 1.0 else "1"
        
        # Formatează stările vecine și utilitățile
        neighbors_str = ', '.join([f"U({n['state']}) = {n['utility']:.2f}" for n in neighbors])
        
        # Formatează probabilitățile de tranziție pentru fiecare acțiune
        transitions_str = []
        for action in actions:
            trans_str = f"{action['action']}: "
            trans_parts = []
            for trans in action['transitions']:
                trans_parts.append(f"T(s, {action['action']}, {trans['next_state']}) = {trans['probability']:.2f}")
            trans_str += ", ".join(trans_parts)
            transitions_str.append(trans_str)
        
        question_text_ro = (
            f"Considerând un mediu stochastic modelat ca un MDP, cu starea curentă s, "
            f"două acțiuni posibile a1 și a2, factorul de discount γ = {gamma_str} și recompensa curentă R(s) = {reward_str}.\n\n"
            f"Știind utilitățile deja calculate ale stărilor vecine: {neighbors_str}.\n\n"
            f"Și probabilitățile de tranziție:\n"
        )
        for trans_str in transitions_str:
            question_text_ro += f"- {trans_str}\n"
        question_text_ro += "\nCare va fi noua utilitate U(s) aplicând o iterație a algoritmului Value Iteration (actualizare Bellman)?"
        
        question_text_en = (
            f"Consider a stochastic environment modeled as an MDP, with current state s, "
            f"two possible actions a₁ and a₂, discount factor γ = {gamma_str} and current reward R(s) = {reward_str}.\n\n"
            f"Given the already calculated utilities of neighboring states: {neighbors_str}.\n\n"
            f"And transition probabilities:\n"
        )
        for trans_str in transitions_str:
            question_text_en += f"- {trans_str}\n"
        question_text_en += "\nWhat will be the new utility U(s) by applying one iteration of the Value Iteration algorithm (Bellman update)?"
        
        # Calculează explicația pas cu pas
        calculation_steps = []
        for idx, action in enumerate(actions):
            step_parts = []
            for trans in action['transitions']:
                neighbor = next((n for n in neighbors if n['state'] == trans['next_state']), None)
                if neighbor:
                    step_parts.append(f"{trans['probability']:.2f} * {neighbor['utility']:.2f}")
            
            expected_util = action_utilities[idx]
            calculation_steps.append(
                f"Pentru {action['action']}: Σ_s' T(s, {action['action']}, s') * U(s') = {' + '.join(step_parts)} = {expected_util:.2f}"
            )
        
        max_action_idx = action_utilities.index(max_utility)
        max_action = actions[max_action_idx]['action']
        
        explanation_ro = (
            f"Formula Value Iteration: U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s')\n\n"
            f"Pasul 1: Calculăm utilitatea așteptată pentru fiecare acțiune:\n"
        )
        for step in calculation_steps:
            explanation_ro += f"- {step}\n"
        
        explanation_ro += (
            f"\nPasul 2: Alegem acțiunea cu utilitatea maximă: max_a = {max_utility:.2f} (pentru {max_action})\n\n"
            f"Pasul 3: Calculăm U(s) = R(s) + γ * max_a = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}"
        )
        
        explanation_en = (
            f"Value Iteration formula: U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s')\n\n"
            f"Step 1: Calculate expected utility for each action:\n"
        )
        for step in calculation_steps:
            # Translate to English
            step_en = step.replace("Pentru", "For").replace(":", ": Σ_s' T(s,")
            explanation_en += f"- {step_en}\n"
        
        explanation_en += (
            f"\nStep 2: Choose action with maximum utility: max_a = {max_utility:.2f} (for {max_action})\n\n"
            f"Step 3: Calculate U(s) = R(s) + γ * max_a = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}"
        )
        
        # Răspuns corect
        correct_answer = {
            'utility': round(new_utility, 2),
            'reward': reward,
            'gamma': gamma,
            'max_action': max_action,
            'max_expected_utility': round(max_utility, 2),
            'action_utilities': [round(u, 2) for u in action_utilities],
            'calculation': f"U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s') = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}",
            'calculation_ro': f"U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s') = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}",
            'explanation': explanation_ro,
            'explanation_ro': explanation_ro,
            'explanation_en': explanation_en
        }
        
        question = Question(
            id=str(uuid.uuid4()),
            type=QuestionType.VALUE_ITERATION,
            text=question_text_ro,
            data={
                'reward': reward,
                'gamma': gamma,
                'neighbors': neighbors,
                'actions': actions,
                'num_neighbors': num_neighbors,
                'question_text_en': question_text_en
            },
            correct_answer=correct_answer,
            difficulty=difficulty,
            based_on_example=None
        )
        
        return question
