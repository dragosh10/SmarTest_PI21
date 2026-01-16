import random
import numpy as np
from typing import Dict, List
import uuid

from ..core.models import Question, QuestionType


class NashEquilibriumGenerator:

    def __init__(self):
        self.game_templates = {
            'prisoners_dilemma': {
                'name': "Prisoner's Dilemma",
                'structure': 'dilemma',
                'dims': (2, 2)
            },
            'stag_hunt': {
                'name': 'Stag Hunt',
                'structure': 'coordination',
                'dims': (2, 2)
            },
            'chicken': {
                'name': 'Chicken Game',
                'structure': 'anti_coordination',
                'dims': (2, 2)
            },
            'matching_pennies': {
                'name': 'Matching Pennies',
                'structure': 'zero_sum',
                'dims': (2, 2)
            },
            'random': {
                'name': 'Random Game',
                'structure': 'random',
                'dims': None  # Will be randomly chosen
            }
        }

        self.strategy_sets = [
            [['Invest', 'Wait'], ['Invest', 'Wait']],
            [['High Price', 'Low Price'], ['High Price', 'Low Price']],
            [['Advertise', 'Don\'t Advertise'], ['Advertise', 'Don\'t Advertise']],
            [['Enter', 'Stay Out'], ['Enter', 'Stay Out']],
            [['Left', 'Right'], ['Left', 'Right']]
        ]
        
        # Strategy labels for generic games (a, b, c, etc.)
        self.generic_labels = ['a', 'b', 'c', 'd', 'e']

    def generate(self, difficulty: str = "medium") -> Question:
        # Difficulty affects dimensions and game complexity
        if difficulty == 'easy':
            # Easy: Only 2x2 games, simpler
            possible_dims = [(2, 2)]
            use_random = random.random() < 0.5  # 50% random, 50% classic
        elif difficulty == 'hard':
            # Hard: Larger matrices, more complex
            possible_dims = [(2, 2), (2, 3), (3, 2), (3, 3)]
            use_random = random.random() < 0.8  # 80% random games
        else:  # medium
            # Medium: Mix of 2x2 and 2x3
            possible_dims = [(2, 2), (2, 3), (3, 2)]
            use_random = random.random() < 0.7  # 70% random games
        
        if use_random:
            template = self.game_templates['random']
            dims = random.choice(possible_dims)
            matrix = self._generate_random_matrix(dims, difficulty)
            strategies = self._generate_generic_strategies(dims)
        else:
            template_key = random.choice(['prisoners_dilemma', 'stag_hunt', 'chicken', 'matching_pennies'])
            template = self.game_templates[template_key]
            dims = template['dims']
            # For easy/medium, use classic games. For hard, might also use random
            if difficulty == 'hard' and random.random() < 0.3:
                dims = random.choice([(2, 3), (3, 2), (3, 3)])
                matrix = self._generate_random_matrix(dims, difficulty)
                strategies = self._generate_generic_strategies(dims)
            else:
                matrix = self._generate_payoff_matrix(template['structure'], difficulty, dims)
                # Use generic labels for variety, or sometimes named strategies
                if random.random() < 0.5:
                    strategies = self._generate_generic_strategies(dims)
                else:
                    strategies = random.choice(self.strategy_sets)
                    # Ensure strategies match dimensions
                    if dims[0] != len(strategies[0]) or dims[1] != len(strategies[1]):
                        strategies = self._generate_generic_strategies(dims)
        
        equilibria = self._find_pure_nash_equilibria(matrix, strategies)
        question_text = self._format_question(strategies, matrix)
        explanation = self._generate_explanation(equilibria, matrix, strategies)

        question = Question(
            id=str(uuid.uuid4()),
            type=QuestionType.NASH_EQUILIBRIUM,
            text=question_text,
            data={
                'strategies': strategies,
                'payoff_matrix': matrix.tolist()
            },
            correct_answer={
                'has_pure_nash': len(equilibria) > 0,
                'equilibria': [
                    {
                        'position': eq['position'],
                        'strategies': eq['strategies'],
                        'payoffs': eq['payoffs']
                    }
                    for eq in equilibria
                ],
                'explanation': explanation
            },
            difficulty=difficulty,
            based_on_example=None if use_random else template['name']
        )

        return question

    def _generate_generic_strategies(self, dims: tuple) -> List[List[str]]:
        """Generate generic strategy labels (a, b, c, ...) for given dimensions."""
        rows, cols = dims
        return [
            [self.generic_labels[i] for i in range(rows)],
            [self.generic_labels[i] for i in range(cols)]
        ]
    
    def _generate_random_matrix(self, dims: tuple, difficulty: str) -> np.ndarray:
        """Generate a random payoff matrix of given dimensions."""
        rows, cols = dims
        matrix = np.zeros((rows, cols, 2), dtype=int)
        
        # Random payoffs based on difficulty
        # Easy: smaller range, simpler numbers
        if difficulty == 'easy':
            min_val, max_val = -2, 5
        # Hard: larger range, more complex numbers
        elif difficulty == 'hard':
            min_val, max_val = -5, 10
        # Medium: moderate range
        else:  # medium
            min_val, max_val = -3, 7
        
        for i in range(rows):
            for j in range(cols):
                matrix[i][j] = [
                    random.randint(min_val, max_val),
                    random.randint(min_val, max_val)
                ]
        
        return matrix

    def _generate_payoff_matrix(self, structure: str, difficulty: str, dims: tuple = (2, 2)) -> np.ndarray:
        rows, cols = dims
        matrix = np.zeros((rows, cols, 2), dtype=int)

        if structure == 'dilemma':
            # Only works for 2x2
            if dims == (2, 2):
                T = random.randint(4, 6)
                R = random.randint(2, 3)
                P = random.randint(0, 1)
                S = random.randint(-3, -1)

                matrix[0][0] = [R, R]
                matrix[0][1] = [S, T]
                matrix[1][0] = [T, S]
                matrix[1][1] = [P, P]
            else:
                # Fallback to random for non-2x2
                return self._generate_random_matrix(dims, difficulty)

        elif structure == 'coordination':
            if dims == (2, 2):
                high1 = random.randint(5, 7)
                high2 = random.randint(4, 6)
                low = random.randint(1, 3)

                matrix[0][0] = [high1, high1]
                matrix[0][1] = [0, low]
                matrix[1][0] = [low, 0]
                matrix[1][1] = [high2, high2]
            else:
                return self._generate_random_matrix(dims, difficulty)

        elif structure == 'anti_coordination':
            if dims == (2, 2):
                good = random.randint(4, 6)
                bad = random.randint(-4, -2)
                mid = random.randint(1, 2)

                matrix[0][0] = [bad, bad]
                matrix[0][1] = [good, mid]
                matrix[1][0] = [mid, good]
                matrix[1][1] = [bad, bad]
            else:
                return self._generate_random_matrix(dims, difficulty)

        elif structure == 'zero_sum':
            if dims == (2, 2):
                vals = random.choice([1, 2, 3])
                matrix[0][0] = [-vals, vals]
                matrix[0][1] = [vals, -vals]
                matrix[1][0] = [vals, -vals]
                matrix[1][1] = [-vals, vals]
            else:
                return self._generate_random_matrix(dims, difficulty)

        return matrix

    def _find_pure_nash_equilibria(self, matrix: np.ndarray,
                                   strategies: List[List[str]]) -> List[Dict]:
        equilibria = []
        rows, cols = matrix.shape[:2]

        for i in range(rows):
            for j in range(cols):
                p1_payoff = matrix[i][j][0]
                p2_payoff = matrix[i][j][1]

                # Find best response for Player 1 given Player 2's strategy j
                p1_best = max([matrix[k][j][0] for k in range(rows)])
                # Find best response for Player 2 given Player 1's strategy i
                p2_best = max([matrix[i][k][1] for k in range(cols)])

                if p1_payoff == p1_best and p2_payoff == p2_best:
                    equilibria.append({
                        'position': [i, j],
                        'strategies': [strategies[0][i], strategies[1][j]],
                        'payoffs': [int(p1_payoff), int(p2_payoff)]
                    })

        return equilibria

    def _format_question(self, strategies: List[List[str]],
                         matrix: np.ndarray) -> str:
        rows, cols = matrix.shape[:2]
        row_strategies = strategies[0]
        col_strategies = strategies[1]
        
        col_width = 14
        
        # Build header
        header = " " * 10 + "Player B\n"
        header += " " * 10
        for col_strat in col_strategies:
            header += f"{col_strat:>{col_width}}"
        header += "\n"
        
        # Build top border
        border_top = " " * 10 + "┌"
        for _ in col_strategies:
            border_top += "─" * col_width + "┬"
        border_top = border_top[:-1] + "┐\n"  # Replace last ┬ with ┐
        
        # Build rows
        rows_text = ""
        for i, row_strat in enumerate(row_strategies):
            if i == 0:
                label = "Player A"
            else:
                label = " " * len("Player A")
            
            rows_text += f"{label:<10}"
            rows_text += f"{row_strat:<8}│"
            
            # Add payoffs
            for j in range(cols):
                p1, p2 = matrix[i][j]
                rows_text += f" ({p1:>2}, {p2:<2})     │"
            rows_text = rows_text[:-1] + "│\n"  # Close row
            
            # Add separator between rows
            if i < rows - 1:
                rows_text += " " * 10 + "├"
                for _ in col_strategies:
                    rows_text += "─" * col_width + "┼"
                rows_text = rows_text[:-1] + "┤\n"
        
        # Build bottom border
        border_bottom = " " * 10 + "└"
        for _ in col_strategies:
            border_bottom += "─" * col_width + "┴"
        border_bottom = border_bottom[:-1] + "┘\n"
        
        question = f"""Consider the following game in normal form:

{header}{border_top}{rows_text}{border_bottom}
Questions:
1. Does this game have a pure strategy Nash Equilibrium?
2. If yes, identify all pure strategy Nash Equilibria.
3. Justify your answer using the definition of Nash Equilibrium.
"""
        return question

    def _generate_explanation(self, equilibria: List[Dict],
                              matrix: np.ndarray,
                              strategies: List[List[str]]) -> str:
        if len(equilibria) == 0:
            return "No pure strategy Nash Equilibrium exists."

        rows, cols = matrix.shape[:2]
        explanations = []
        for eq in equilibria:
            i, j = eq['position']
            s1, s2 = eq['strategies']
            p1, p2 = eq['payoffs']

            # Find all alternative strategies for each player
            alt_p1_strategies = [strategies[0][k] for k in range(rows) if k != i]
            alt_p2_strategies = [strategies[1][k] for k in range(cols) if k != j]
            
            # Find best alternative payoffs
            p1_alternatives = [matrix[k][j][0] for k in range(rows) if k != i]
            p2_alternatives = [matrix[i][k][1] for k in range(cols) if k != j]
            
            p1_max_alt = max(p1_alternatives) if p1_alternatives else p1
            p2_max_alt = max(p2_alternatives) if p2_alternatives else p2

            exp = f"""({s1}, {s2}) is a Pure Strategy Nash Equilibrium:

Player A Analysis:
- Current payoff: {p1}
- Alternative strategies: {', '.join(alt_p1_strategies)}
- Best alternative payoff: {p1_max_alt}
- No incentive to deviate ({p1} >= {p1_max_alt})

Player B Analysis:
- Current payoff: {p2}
- Alternative strategies: {', '.join(alt_p2_strategies)}
- Best alternative payoff: {p2_max_alt}
- No incentive to deviate ({p2} >= {p2_max_alt})

Both players play best response.
"""
            explanations.append(exp)

        return "\n\n".join(explanations)