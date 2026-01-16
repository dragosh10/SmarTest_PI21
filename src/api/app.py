import warnings
from collections import OrderedDict
from datetime import datetime
import uuid

warnings.filterwarnings("ignore", category=RuntimeWarning)

from flask import Flask, jsonify, request
from flask_cors import CORS

# Core imports
from ..generators.nash_generator import NashEquilibriumGenerator
from ..evaluators.nash_evaluator import NashEquilibriumEvaluator

from ..generators.minmax_alpha_beta import generate_minmax_alpha_beta_question
from ..evaluators.minmax_alpha_beta import evaluate_minmax_alpha_beta

from ..generators.backtracking_csp import BacktrackingCSPGenerator
from ..evaluators.backtracking_csp import BacktrackingCSPEvaluator

from ..generators.problem_strategy_selection import ProblemStrategySelectionGenerator
from ..evaluators.problem_strategy_selection import ProblemStrategySelectionEvaluator

from ..generators.q_learning import QLearningGenerator
from ..evaluators.q_learning import QLearningEvaluator

from ..generators.perceptron import PerceptronGenerator
from ..evaluators.perceptron import PerceptronEvaluator

from ..generators.value_iteration import ValueIterationGenerator
from ..evaluators.value_iteration import ValueIterationEvaluator

from ..core.models import Answer, Question, QuestionType
from ..utils.json_handler import (
    save_question,
    save_evaluation,
    load_statistics,
    load_question,
)
from ..utils.pdf_generator import generate_question_pdf, generate_test_pdf, generate_test_with_answers_pdf
from ..utils.pdf_extractor import extract_answer_from_pdf


# --------------------------
# LRU CACHE
# --------------------------
class LRUCache:
    def __init__(self, maxsize=100):
        self.cache = OrderedDict()
        self.maxsize = maxsize

    def get(self, key):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        return None

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        else:
            if len(self.cache) >= self.maxsize:
                self.cache.popitem(last=False)
        self.cache[key] = value


# --------------------------
# APP FACTORY
# --------------------------
def create_app():
    app = Flask(__name__)
    CORS(app)

    nash_generator = NashEquilibriumGenerator()
    nash_evaluator = NashEquilibriumEvaluator()
    
    csp_generator = BacktrackingCSPGenerator()
    csp_evaluator = BacktrackingCSPEvaluator()
    
    strategy_generator = ProblemStrategySelectionGenerator()
    strategy_evaluator = ProblemStrategySelectionEvaluator()
    
    qlearning_generator = QLearningGenerator()
    qlearning_evaluator = QLearningEvaluator()
    
    perceptron_generator = PerceptronGenerator()
    perceptron_evaluator = PerceptronEvaluator()
    
    value_iteration_generator = ValueIterationGenerator()
    value_iteration_evaluator = ValueIterationEvaluator()

    questions_cache = LRUCache(maxsize=100)

    # --------------------------
    # HEALTH
    # --------------------------
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "timestamp": datetime.now().isoformat()
        })

    # --------------------------
    # GENERATE QUESTION
    # --------------------------
    @app.route("/api/questions/generate", methods=["POST"])
    def generate_question():
        data = request.json or {}
        question_type = data.get("type", "nash_equilibrium")
        difficulty = data.get("difficulty", "medium")

        # -------- NASH ----------
        if question_type == "nash_equilibrium":
            question = nash_generator.generate(difficulty)

        # -------- MINMAX + ALPHA-BETA ----------
        elif question_type == "minmax_alpha_beta":
            qdata = generate_minmax_alpha_beta_question()

            question = Question(
                id=str(uuid.uuid4()),
                # 🔴 folosim enum-ul EXISTENT ca să nu crape json_handler
                type=QuestionType.NASH_EQUILIBRIUM,
                text=qdata["question"],
                data={
                    "kind": "minmax_alpha_beta",   # ✅ IDENTIFICATOR CLAR
                    "tree": qdata["data"],
                },
                correct_answer=qdata["solution"],
            )

        # -------- BACKTRACKING CSP ----------
        elif question_type == "backtracking_csp":
            question = csp_generator.generate(difficulty)

        # -------- PROBLEM STRATEGY SELECTION ----------
        elif question_type == "problem_strategy_selection":
            question = strategy_generator.generate(difficulty)

        # -------- Q-LEARNING ----------
        elif question_type == "q_learning":
            question = qlearning_generator.generate(difficulty)

        # -------- PERCEPTRON ----------
        elif question_type == "perceptron":
            question = perceptron_generator.generate(difficulty)

        # -------- VALUE ITERATION ----------
        elif question_type == "value_iteration":
            question = value_iteration_generator.generate(difficulty)

        else:
            return jsonify({"error": "Question type not implemented"}), 400

        questions_cache.put(question.id, question)
        save_question(question)

        response = question.to_dict()
        response.pop("correct_answer", None)
        return jsonify(response)

    # --------------------------
    # EVALUATE ANSWER
    # --------------------------
    @app.route("/api/evaluate", methods=["POST"])
    def evaluate_answer():
        data = request.json or {}
        question_id = data.get("question_id")
        user_answer = data.get("answer")

        if not question_id or user_answer is None:
            return jsonify({"error": "Missing question_id or answer"}), 400

        question = questions_cache.get(question_id)
        if not question:
            question = load_question(question_id)
            if not question:
                return jsonify({"error": "Question not found"}), 404
            questions_cache.put(question_id, question)

        # ==========================
        # MINMAX + ALPHA-BETA
        # ==========================
        if isinstance(question.data, dict) and question.data.get("kind") == "minmax_alpha_beta":
            if not isinstance(user_answer, dict):
                return jsonify({"error": "MinMax answer must be object"}), 400

            evaluation = evaluate_minmax_alpha_beta(
                question_payload={
                    "solution": question.correct_answer
                },
                user_answer=user_answer
            )

            return jsonify(evaluation)

        # ==========================
        # BACKTRACKING CSP
        # ==========================
        if question.type == QuestionType.BACKTRACKING_CSP:
            if not isinstance(user_answer, str):
                return jsonify({"error": "CSP answer must be string"}), 400

            answer = Answer(
                question_id=question_id,
                user_answer=user_answer
            )

            evaluation = csp_evaluator.evaluate(question, answer)
            save_evaluation(evaluation)

            response = evaluation.to_dict()
            response["correct_answer"] = question.correct_answer
            return jsonify(response)

        # ==========================
        # PROBLEM STRATEGY SELECTION
        # ==========================
        if question.type == QuestionType.PROBLEM_STRATEGY_SELECTION:
            if not isinstance(user_answer, str):
                return jsonify({"error": "Strategy selection answer must be string"}), 400

            answer = Answer(
                question_id=question_id,
                user_answer=user_answer
            )

            evaluation = strategy_evaluator.evaluate(question, answer)
            save_evaluation(evaluation)

            response = evaluation.to_dict()
            response["correct_answer"] = question.correct_answer
            return jsonify(response)

        # ==========================
        # Q-LEARNING
        # ==========================
        if question.type == QuestionType.Q_LEARNING:
            if not isinstance(user_answer, str):
                return jsonify({"error": "Q-Learning answer must be string"}), 400

            answer = Answer(
                question_id=question_id,
                user_answer=user_answer
            )

            evaluation = qlearning_evaluator.evaluate(question, answer)
            save_evaluation(evaluation)

            response = evaluation.to_dict()
            response["correct_answer"] = question.correct_answer
            return jsonify(response)

        # ==========================
        # PERCEPTRON
        # ==========================
        if question.type == QuestionType.PERCEPTRON:
            if not isinstance(user_answer, str):
                return jsonify({"error": "Perceptron answer must be string"}), 400

            answer = Answer(
                question_id=question_id,
                user_answer=user_answer
            )

            evaluation = perceptron_evaluator.evaluate(question, answer)
            save_evaluation(evaluation)

            response = evaluation.to_dict()
            response["correct_answer"] = question.correct_answer
            return jsonify(response)

        # ==========================
        # VALUE ITERATION
        # ==========================
        if question.type == QuestionType.VALUE_ITERATION:
            if not isinstance(user_answer, str):
                return jsonify({"error": "Value Iteration answer must be string"}), 400

            answer = Answer(
                question_id=question_id,
                user_answer=user_answer
            )

            evaluation = value_iteration_evaluator.evaluate(question, answer)
            save_evaluation(evaluation)

            response = evaluation.to_dict()
            response["correct_answer"] = question.correct_answer
            return jsonify(response)

        # ==========================
        # NASH
        # ==========================
        if not isinstance(user_answer, str):
            return jsonify({"error": "Nash answer must be string"}), 400

        answer = Answer(
            question_id=question_id,
            user_answer=user_answer
        )

        evaluation = nash_evaluator.evaluate(question, answer)
        save_evaluation(evaluation)

        response = evaluation.to_dict()
        response["correct_answer"] = question.correct_answer
        return jsonify(response)

    # --------------------------
    # STATISTICS
    # --------------------------
    @app.route("/api/statistics", methods=["GET"])
    def get_statistics():
        return jsonify(load_statistics())

    # --------------------------
    # DOWNLOAD PDF
    # --------------------------
    @app.route("/api/questions/<question_id>/pdf", methods=["GET"])
    def download_question_pdf(question_id):
        # Try to get question from cache first
        question = questions_cache.get(question_id)
        if not question:
            question = load_question(question_id)
            if not question:
                return jsonify({"error": "Question not found"}), 404
            questions_cache.put(question_id, question)
        
        try:
            # Generate PDF
            pdf_buffer = generate_question_pdf(question.to_dict())
            
            # Return PDF as downloadable file
            from flask import send_file
            return send_file(
                pdf_buffer,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=f'question_{question_id[:8]}.pdf'
            )
        except Exception as e:
            return jsonify({"error": f"Failed to generate PDF: {str(e)}"}), 500

    # --------------------------
    # DOWNLOAD TEST PDF
    # --------------------------
    @app.route("/api/test/pdf", methods=["POST"])
    def download_test_pdf():
        data = request.json or {}
        question_ids = data.get('question_ids', [])
        
        if not question_ids:
            return jsonify({"error": "No question IDs provided"}), 400
        
        try:
            # Load all questions
            questions = []
            for question_id in question_ids:
                question = questions_cache.get(question_id)
                if not question:
                    question = load_question(question_id)
                    if question:
                        questions_cache.put(question_id, question)
                
                if question:
                    questions.append(question.to_dict())
            
            if not questions:
                return jsonify({"error": "No valid questions found"}), 404
            
            # Generate test PDF
            pdf_buffer = generate_test_pdf(questions)
            
            # Return PDF as downloadable file
            from flask import send_file
            return send_file(
                pdf_buffer,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=f'test_{len(questions)}_questions.pdf'
            )
        except Exception as e:
            return jsonify({"error": f"Failed to generate test PDF: {str(e)}"}), 500

    # --------------------------
    # DOWNLOAD TEST PDF WITH ANSWERS
    # --------------------------
    @app.route("/api/test/pdf/answers", methods=["POST"])
    def download_test_with_answers_pdf():
        data = request.json or {}
        question_ids = data.get('question_ids', [])
        
        if not question_ids:
            return jsonify({"error": "No question IDs provided"}), 400
        
        try:
            # Load all questions WITH correct answers
            questions = []
            for question_id in question_ids:
                question = questions_cache.get(question_id)
                if not question:
                    question = load_question(question_id)
                    if question:
                        questions_cache.put(question_id, question)
                
                if question:
                    # Include correct_answer in the dict
                    q_dict = question.to_dict()
                    questions.append(q_dict)
            
            if not questions:
                return jsonify({"error": "No valid questions found"}), 404
            
            # Generate test PDF with answers
            pdf_buffer = generate_test_with_answers_pdf(questions)
            
            # Return PDF as downloadable file
            from flask import send_file
            return send_file(
                pdf_buffer,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=f'test_{len(questions)}_questions_with_answers.pdf'
            )
        except Exception as e:
            return jsonify({"error": f"Failed to generate test PDF with answers: {str(e)}"}), 500

    # --------------------------
    # SOLVE CUSTOM QUESTION
    # --------------------------
    @app.route("/api/questions/solve/nash", methods=["POST"])
    def solve_custom_nash():
        """Solve a custom Nash equilibrium problem provided by the user"""
        data = request.json or {}
        
        try:
            # Extract payoff matrix and strategies from user input
            payoff_matrix = data.get('payoff_matrix')
            strategies = data.get('strategies')
            
            if not payoff_matrix or not strategies:
                return jsonify({"error": "Missing payoff_matrix or strategies"}), 400
            
            # Convert to proper format
            import numpy as np
            matrix = np.array(payoff_matrix)
            
            # Find Nash equilibria using the same logic as generator
            equilibria = []
            rows = len(strategies[0])
            cols = len(strategies[1])
            
            for i in range(rows):
                for j in range(cols):
                    p1_payoff = matrix[i][j][0]
                    p2_payoff = matrix[i][j][1]
                    
                    # Find best response for Player 1 given Player 2's strategy j
                    p1_best = max([matrix[k][j][0] for k in range(rows)])
                    # Find best response for Player 2 given Player 1's strategy i
                    p2_best = max([matrix[i][k][1] for k in range(cols)])
                    
                    # Check if this is a Nash equilibrium
                    if p1_payoff == p1_best and p2_payoff == p2_best:
                        equilibria.append({
                            'position': [i, j],
                            'strategies': [strategies[0][i], strategies[1][j]],
                            'payoffs': [int(p1_payoff), int(p2_payoff)]
                        })
            
            has_pure_nash = len(equilibria) > 0
            
            # Generate explanation
            if has_pure_nash:
                explanation = f"Found {len(equilibria)} pure strategy Nash equilibrium/equilibria. "
                for eq in equilibria:
                    explanation += f"At ({eq['strategies'][0]}, {eq['strategies'][1]}) with payoffs ({eq['payoffs'][0]}, {eq['payoffs'][1]}), "
                    explanation += f"neither player can improve by unilaterally changing their strategy. "
            else:
                explanation = "No pure strategy Nash equilibrium exists in this game."
            
            return jsonify({
                'has_pure_nash': has_pure_nash,
                'equilibria': equilibria,
                'explanation': explanation
            })
        except Exception as e:
            return jsonify({"error": f"Failed to solve Nash problem: {str(e)}"}), 500

    @app.route("/api/questions/solve/minmax", methods=["POST"])
    def solve_custom_minmax():
        """Solve a custom MinMax + Alpha-Beta problem provided by the user"""
        data = request.json or {}
        
        try:
            tree = data.get('tree')
            root_id = data.get('root_id')
            
            if not tree or root_id is None:
                return jsonify({"error": "Missing tree or root_id"}), 400
            
            # The generator expects integer IDs, but users might provide string IDs
            # We need to handle both cases
            import math
            
            def minmax_with_alpha_beta(node_id, tree_dict, maximizing_player, alpha=-math.inf, beta=math.inf, visited_counter=None):
                """MinMax with Alpha-Beta pruning that works with any node ID type"""
                if visited_counter is None:
                    visited_counter = [0]
                
                node = tree_dict[node_id]
                children = node.get('children', [])
                
                # Leaf node
                if not children:
                    visited_counter[0] += 1
                    return node['value']
                
                if maximizing_player:
                    value = -math.inf
                    for child_id in children:
                        child_value = minmax_with_alpha_beta(
                            child_id, tree_dict, False, alpha, beta, visited_counter
                        )
                        value = max(value, child_value)
                        alpha = max(alpha, value)
                        if beta <= alpha:
                            break
                    return value
                else:
                    value = math.inf
                    for child_id in children:
                        child_value = minmax_with_alpha_beta(
                            child_id, tree_dict, True, alpha, beta, visited_counter
                        )
                        value = min(value, child_value)
                        beta = min(beta, value)
                        if beta <= alpha:
                            break
                    return value
            
            visited_leaves = [0]
            root_value = minmax_with_alpha_beta(root_id, tree, True, -math.inf, math.inf, visited_leaves)
            
            return jsonify({
                'root_value': int(root_value),
                'visited_leaves': visited_leaves[0]
            })
        except Exception as e:
            return jsonify({"error": f"Failed to solve MinMax problem: {str(e)}"}), 500

    @app.route("/api/questions/solve/csp", methods=["POST"])
    def solve_custom_csp():
        """Solve a custom Backtracking CSP problem provided by the user"""
        data = request.json or {}
        
        try:
            variables = data.get('variables', [])
            domains = data.get('domains', {})
            constraints_input = data.get('constraints', [])
            initial_assignment = data.get('initial_assignment', {})
            optimization = data.get('optimization', 'none')
            
            if not variables or not domains:
                return jsonify({"error": "Missing variables or domains"}), 400
            
            # Convert optimization if needed
            if optimization.lower() == 'none':
                optimization = 'FC'  # Default to Forward Checking
            
            # Convert constraints format from frontend to generator format
            # Frontend: {"variable": "X1", "related_variable": "X2", "relation": "!="}
            # Generator: {"var1": "X1", "var2": "X2", "type": "!="}
            constraints = []
            for c in constraints_input:
                if 'variable' in c and 'related_variable' in c and 'relation' in c:
                    constraints.append({
                        'var1': c['variable'],
                        'var2': c['related_variable'],
                        'type': c['relation']
                    })
                elif 'var1' in c and 'var2' in c and 'type' in c:
                    # Already in correct format
                    constraints.append(c)
            
            # Solve using backtracking from generator
            from ..generators.backtracking_csp import BacktrackingCSPGenerator
            generator = BacktrackingCSPGenerator()
            
            # Use the generator's _solve_csp method
            solution = generator._solve_csp(
                variables, domains, constraints, initial_assignment, optimization
            )
            
            if solution:
                return jsonify({
                    'assignment': solution,
                    'explanation': f"Solution found using backtracking with {optimization} optimization."
                })
            else:
                return jsonify({
                    'assignment': None,
                    'explanation': "No solution exists for this CSP problem."
                })
        except Exception as e:
            return jsonify({"error": f"Failed to solve CSP problem: {str(e)}"}), 500

    @app.route("/api/questions/solve/strategy", methods=["POST"])
    def solve_custom_strategy():
        """Solve a custom Problem Strategy Selection question provided by the user"""
        data = request.json or {}
        
        try:
            problem = data.get('problem')
            problem_name = data.get('problem_name', '')
            instance = data.get('instance', '')
            available_strategies = data.get('available_strategies', [])
            
            if not problem:
                return jsonify({"error": "Missing problem identifier"}), 400
            
            # Use the generator to determine the correct strategy
            correct_strategy_info = strategy_generator.problems.get(problem)
            
            if not correct_strategy_info:
                return jsonify({"error": f"Unknown problem: {problem}"}), 400
            
            # Return the correct strategy and reasoning
            return jsonify({
                'strategy': correct_strategy_info['correct_strategy'],
                'strategy_ro': correct_strategy_info.get('correct_strategy_ro', correct_strategy_info['correct_strategy']),
                'reasoning': correct_strategy_info['reasoning'],
                'reasoning_ro': correct_strategy_info.get('reasoning_ro', correct_strategy_info['reasoning']),
                'problem': problem,
                'problem_name': correct_strategy_info['name'],
                'problem_name_ro': correct_strategy_info.get('name_ro', correct_strategy_info['name'])
            })
        except Exception as e:
            return jsonify({"error": f"Failed to solve strategy selection problem: {str(e)}"}), 500

    @app.route("/api/questions/solve/qlearning", methods=["POST"])
    def solve_custom_qlearning():
        """Solve a custom Q-Learning question provided by the user"""
        data = request.json or {}
        
        try:
            alpha = data.get('alpha')
            gamma = data.get('gamma')
            reward = data.get('reward', data.get('r'))
            q_current = data.get('q_current', data.get('q_s_a'))
            q_next_max = data.get('q_next_max', data.get('max_q_next'))
            
            if alpha is None or gamma is None or reward is None or q_current is None or q_next_max is None:
                return jsonify({"error": "Missing required parameters: alpha, gamma, reward, q_current, q_next_max"}), 400
            
            # Convert to float
            try:
                alpha = float(alpha)
                gamma = float(gamma)
                reward = float(reward)
                q_current = float(q_current)
                q_next_max = float(q_next_max)
            except (ValueError, TypeError):
                return jsonify({"error": "All parameters must be numeric values"}), 400
            
            # Calculate Q(s,a) using Q-Learning formula
            # Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s', a') - Q(s,a)]
            q_new = q_current + alpha * (reward + gamma * q_next_max - q_current)
            q_new = round(q_new, 2)
            
            calculation = f"{q_current} + {alpha} * [{reward} + {gamma} * {q_next_max} - {q_current}] = {q_new}"
            
            explanation = (
                f"Folosind formula Q-Learning: Q(s,a) = Q(s,a) + α[r + γ max Q(s', a') - Q(s,a)], "
                f"obținem: Q(s,a) = {q_current} + {alpha} * [{reward} + {gamma} * {q_next_max} - {q_current}] = {q_new}."
            )
            
            explanation_en = (
                f"Using the Q-Learning formula: Q(s,a) = Q(s,a) + α[r + γ max Q(s', a') - Q(s,a)], "
                f"we get: Q(s,a) = {q_current} + {alpha} * [{reward} + {gamma} * {q_next_max} - {q_current}] = {q_new}."
            )
            
            return jsonify({
                'q_new': q_new,
                'calculation': calculation,
                'calculation_ro': calculation,
                'explanation': explanation,
                'explanation_ro': explanation,
                'explanation_en': explanation_en
            })
        except Exception as e:
            return jsonify({"error": f"Failed to solve Q-Learning problem: {str(e)}"}), 500

    @app.route("/api/questions/solve/perceptron", methods=["POST"])
    def solve_custom_perceptron():
        """Solve a custom Perceptron question provided by the user"""
        data = request.json or {}
        
        try:
            inputs = data.get('inputs', [])
            weights = data.get('weights', [])
            bias = data.get('bias', 0)
            activation_function = data.get('activation_function', 'relu')
            
            if not inputs or not weights:
                return jsonify({"error": "Missing inputs or weights"}), 400
            
            if len(inputs) != len(weights):
                return jsonify({"error": "Number of inputs must match number of weights"}), 400
            
            # Convert to float
            try:
                inputs = [float(x) for x in inputs]
                weights = [float(w) for w in weights]
                bias = float(bias)
            except (ValueError, TypeError):
                return jsonify({"error": "All values must be numeric"}), 400
            
            # Calculate weighted sum
            weighted_sum = sum(w * x for w, x in zip(weights, inputs)) + bias
            
            # Apply activation function
            from ..generators.perceptron import PerceptronGenerator
            generator = PerceptronGenerator()
            output = generator._apply_activation(activation_function, weighted_sum)
            output = round(output, 3)
            
            activation_names = {
                'relu': 'ReLU (Rectified Linear Unit)',
                'step': 'Treaptă',
                'sigmoid': 'Sigmoidă'
            }
            activation_name_ro = activation_names.get(activation_function, activation_function)
            
            calculation = generator._format_calculation(weights, inputs, bias)
            
            explanation = (
                f"Pasul 1: Calculăm suma ponderată: Σ(w_i * x_i) + b = "
                f"{calculation} = {round(weighted_sum, 3)}\n\n"
                f"Pasul 2: Aplicăm funcția de activare {activation_name_ro}: "
                f"{generator._get_activation_explanation(activation_function, weighted_sum, output)}"
            )
            
            explanation_en = (
                f"Step 1: Calculate weighted sum: Σ(w_i * x_i) + b = "
                f"{calculation} = {round(weighted_sum, 3)}\n\n"
                f"Step 2: Apply activation function {activation_function}: "
                f"{generator._get_activation_explanation_en(activation_function, weighted_sum, output)}"
            )
            
            return jsonify({
                'output': output,
                'weighted_sum': round(weighted_sum, 3),
                'activation_function': activation_function,
                'activation_name_ro': activation_name_ro,
                'calculation': f"{calculation} = {round(weighted_sum, 3)}",
                'calculation_ro': f"{calculation} = {round(weighted_sum, 3)}",
                'explanation': explanation,
                'explanation_ro': explanation,
                'explanation_en': explanation_en
            })
        except Exception as e:
            return jsonify({"error": f"Failed to solve Perceptron problem: {str(e)}"}), 500

    @app.route("/api/questions/solve/valueiteration", methods=["POST"])
    def solve_custom_value_iteration():
        """Solve a custom Value Iteration question provided by the user"""
        data = request.json or {}
        
        try:
            reward = data.get('reward', 0)
            gamma = data.get('gamma', 0.9)
            neighbors = data.get('neighbors', [])  # List of {state: str, utility: float}
            actions = data.get('actions', [])  # List of {action: str, transitions: [{next_state: str, probability: float}]}
            
            if not neighbors or not actions:
                return jsonify({"error": "Missing neighbors or actions"}), 400
            
            # Calculate utility for each action
            action_utilities = []
            for action in actions:
                expected_utility = 0.0
                for trans in action.get('transitions', []):
                    # Find utility of next state
                    neighbor = next((n for n in neighbors if n.get('state') == trans.get('next_state')), None)
                    if neighbor:
                        expected_utility += trans.get('probability', 0) * neighbor.get('utility', 0)
                action_utilities.append(expected_utility)
            
            # Find maximum utility
            max_utility = max(action_utilities) if action_utilities else 0
            max_action_idx = action_utilities.index(max_utility) if action_utilities else 0
            max_action = actions[max_action_idx].get('action', 'a_1') if actions else 'a_1'
            
            # Calculate U(s) = R(s) + γ * max_a
            new_utility = reward + gamma * max_utility
            
            # Format calculation steps
            calculation_steps = []
            for idx, action in enumerate(actions):
                step_parts = []
                for trans in action.get('transitions', []):
                    neighbor = next((n for n in neighbors if n.get('state') == trans.get('next_state')), None)
                    if neighbor:
                        prob = trans.get('probability', 0)
                        util = neighbor.get('utility', 0)
                        step_parts.append(f"{prob:.2f} * {util:.2f}")
                
                expected_util = action_utilities[idx]
                calculation_steps.append(
                    f"Pentru {action.get('action', 'a')}: Σ_s' T(s, {action.get('action', 'a')}, s') * U(s') = {' + '.join(step_parts)} = {expected_util:.2f}"
                )
            
            explanation = (
                f"Formula Value Iteration: U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s')\n\n"
                f"Pasul 1: Calculăm utilitatea așteptată pentru fiecare acțiune:\n"
            )
            for step in calculation_steps:
                explanation += f"- {step}\n"
            
            explanation += (
                f"\nPasul 2: Alegem acțiunea cu utilitatea maximă: max_a = {max_utility:.2f} (pentru {max_action})\n\n"
                f"Pasul 3: Calculăm U(s) = R(s) + γ * max_a = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}"
            )
            
            return jsonify({
                'utility': round(new_utility, 2),
                'reward': reward,
                'gamma': gamma,
                'max_action': max_action,
                'max_expected_utility': round(max_utility, 2),
                'action_utilities': [round(u, 2) for u in action_utilities],
                'calculation': f"U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s') = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}",
                'calculation_ro': f"U(s) = R(s) + γ * max_a Σ_s' T(s, a, s') * U(s') = {reward:.2f} + {gamma:.2f} * {max_utility:.2f} = {new_utility:.2f}",
                'explanation': explanation,
                'explanation_ro': explanation,
                'explanation_en': explanation
            })
        except Exception as e:
            return jsonify({"error": f"Failed to solve Value Iteration problem: {str(e)}"}), 500

    # --------------------------
    # EXTRACT TEXT FROM PDF
    # --------------------------
    @app.route("/api/extract/text", methods=["POST"])
    def extract_text_from_pdf_route():
        """Extract plain text from an uploaded PDF file"""
        if 'pdf_file' not in request.files:
            return jsonify({"error": "No PDF file provided"}), 400
        
        pdf_file = request.files['pdf_file']
        
        if pdf_file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not pdf_file.filename.endswith('.pdf'):
            return jsonify({"error": "File must be a PDF"}), 400
        
        try:
            from ..utils.pdf_extractor import extract_text_from_pdf
            
            # Extract text from PDF
            extracted_text = extract_text_from_pdf(pdf_file)
            
            return jsonify({
                'text': extracted_text,
                'filename': pdf_file.filename
            })
        except Exception as e:
            return jsonify({"error": f"Failed to extract text from PDF: {str(e)}"}), 500

    # --------------------------
    # UPLOAD PDF ANSWER
    # --------------------------
    @app.route("/api/evaluate/pdf", methods=["POST"])
    def evaluate_pdf_answer():
        # Check if file is present
        if 'pdf_file' not in request.files:
            return jsonify({"error": "No PDF file uploaded"}), 400
        
        pdf_file = request.files['pdf_file']
        question_id = request.form.get('question_id')
        
        if not question_id:
            return jsonify({"error": "Missing question_id"}), 400
        
        if pdf_file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Get question
        question = questions_cache.get(question_id)
        if not question:
            question = load_question(question_id)
            if not question:
                return jsonify({"error": "Question not found"}), 404
            questions_cache.put(question_id, question)
        
        try:
            # Determine question type
            if isinstance(question.data, dict) and question.data.get("kind") == "minmax_alpha_beta":
                question_type = "minmax_alpha_beta"
            elif question.type == QuestionType.BACKTRACKING_CSP:
                question_type = "backtracking_csp"
            elif question.type == QuestionType.PROBLEM_STRATEGY_SELECTION:
                question_type = "problem_strategy_selection"
            elif question.type == QuestionType.Q_LEARNING:
                question_type = "q_learning"
            elif question.type == QuestionType.PERCEPTRON:
                question_type = "perceptron"
            elif question.type == QuestionType.VALUE_ITERATION:
                question_type = "value_iteration"
            else:
                question_type = "nash_equilibrium"
            
            # Extract answer from PDF
            extracted_answer = extract_answer_from_pdf(pdf_file, question_type)
            
            # Evaluate based on question type
            if question_type == "minmax_alpha_beta":
                evaluation = evaluate_minmax_alpha_beta(
                    question_payload={"solution": question.correct_answer},
                    user_answer=extracted_answer
                )
                return jsonify(evaluation)
            
            elif question_type == "backtracking_csp":
                answer = Answer(
                    question_id=question_id,
                    user_answer=extracted_answer
                )
                evaluation = csp_evaluator.evaluate(question, answer)
                save_evaluation(evaluation)
                response = evaluation.to_dict()
                response["correct_answer"] = question.correct_answer
                return jsonify(response)
            
            elif question_type == "problem_strategy_selection":
                answer = Answer(
                    question_id=question_id,
                    user_answer=extracted_answer
                )
                evaluation = strategy_evaluator.evaluate(question, answer)
                save_evaluation(evaluation)
                response = evaluation.to_dict()
                response["correct_answer"] = question.correct_answer
                return jsonify(response)
            
            elif question_type == "q_learning":
                answer = Answer(
                    question_id=question_id,
                    user_answer=extracted_answer
                )
                evaluation = qlearning_evaluator.evaluate(question, answer)
                save_evaluation(evaluation)
                response = evaluation.to_dict()
                response["correct_answer"] = question.correct_answer
                return jsonify(response)
            
            elif question_type == "perceptron":
                answer = Answer(
                    question_id=question_id,
                    user_answer=extracted_answer
                )
                evaluation = perceptron_evaluator.evaluate(question, answer)
                save_evaluation(evaluation)
                response = evaluation.to_dict()
                response["correct_answer"] = question.correct_answer
                return jsonify(response)
            
            elif question_type == "value_iteration":
                answer = Answer(
                    question_id=question_id,
                    user_answer=extracted_answer
                )
                evaluation = value_iteration_evaluator.evaluate(question, answer)
                save_evaluation(evaluation)
                response = evaluation.to_dict()
                response["correct_answer"] = question.correct_answer
                return jsonify(response)
            
            else:  # Nash Equilibrium
                answer = Answer(
                    question_id=question_id,
                    user_answer=extracted_answer
                )
                evaluation = nash_evaluator.evaluate(question, answer)
                save_evaluation(evaluation)
                response = evaluation.to_dict()
                response["correct_answer"] = question.correct_answer
                return jsonify(response)
            
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            return jsonify({"error": f"Failed to process PDF: {str(e)}"}), 500

    return app


# --------------------------
# RUN
# --------------------------
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
