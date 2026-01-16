import random
import math
from typing import Dict, List, Any
import uuid

from ..core.models import Question, QuestionType


class PerceptronGenerator:
    """
    Generator pentru întrebări despre Perceptron (neuron artificial).
    Generează întrebări despre calcularea ieșirii unui perceptron cu diferite funcții de activare:
    - ReLU (Rectified Linear Unit)
    - Treaptă (Step/Heaviside)
    - Sigmoidă
    """

    def __init__(self):
        # Funcții de activare disponibile
        self.activation_functions = {
            'relu': {
                'name': 'ReLU',
                'name_ro': 'ReLU (Rectified Linear Unit)',
                'description': 'f(x) = max(0, x)'
            },
            'step': {
                'name': 'Step',
                'name_ro': 'Treaptă',
                'description': 'f(x) = 1 dacă x >= 0, altfel 0'
            },
            'sigmoid': {
                'name': 'Sigmoid',
                'name_ro': 'Sigmoidă',
                'description': 'f(x) = 1 / (1 + e^(-x))'
            }
        }

    def generate(self, difficulty: str = "medium") -> Question:
        """
        Generează o întrebare Perceptron despre calcularea ieșirii.
        """
        # Alege numărul de intrări în funcție de dificultate
        if difficulty == 'easy':
            num_inputs = 2
            input_range = (-2, 2)
            weight_range = (-1, 1)
            bias_range = (-0.5, 0.5)
        elif difficulty == 'hard':
            num_inputs = random.randint(4, 6)
            input_range = (-5, 5)
            weight_range = (-2, 2)
            bias_range = (-1, 1)
        else:  # medium
            num_inputs = 3
            input_range = (-3, 3)
            weight_range = (-1, 1)
            bias_range = (-1, 1)
        
        # Generează intrările
        inputs = [round(random.uniform(input_range[0], input_range[1]), 1) for _ in range(num_inputs)]
        
        # Generează ponderile
        weights = [round(random.uniform(weight_range[0], weight_range[1]), 1) for _ in range(num_inputs)]
        
        # Generează bias-ul
        bias = round(random.uniform(bias_range[0], bias_range[1]), 1)
        
        # Alege funcția de activare
        activation_type = random.choice(list(self.activation_functions.keys()))
        activation = self.activation_functions[activation_type]
        
        # Calculează ieșirea
        # Pas 1: Calculăm suma ponderată
        weighted_sum = sum(w * x for w, x in zip(weights, inputs)) + bias
        
        # Pas 2: Aplicăm funcția de activare
        output = self._apply_activation(activation_type, weighted_sum)
        
        # Formatează întrebarea
        inputs_str = ', '.join([f'x{i+1}={inputs[i]}' for i in range(num_inputs)])
        weights_str = ', '.join([f'w{i+1}={weights[i]}' for i in range(num_inputs)])
        
        question_text_ro = (
            f"Se dă un neuron artificial (Perceptron) cu {num_inputs} intrări "
            f"({inputs_str}), ponderile asociate ({weights_str}) și un bias b = {bias}.\n\n"
            f"Care este ieșirea neuronului dacă funcția de activare este {activation['name_ro']}?"
        )
        
        question_text_en = (
            f"Given an artificial neuron (Perceptron) with {num_inputs} inputs "
            f"({inputs_str}), associated weights ({weights_str}) and a bias b = {bias}.\n\n"
            f"What is the output of the neuron if the activation function is {activation['name']}?"
        )
        
        # Răspuns corect
        correct_answer = {
            'output': output,
            'weighted_sum': round(weighted_sum, 3),
            'activation_function': activation_type,
            'activation_name': activation['name'],
            'activation_name_ro': activation['name_ro'],
            'calculation': f"Σ(w_i * x_i) + b = {self._format_calculation(weights, inputs, bias)} = {round(weighted_sum, 3)}",
            'calculation_ro': f"Σ(w_i * x_i) + b = {self._format_calculation(weights, inputs, bias)} = {round(weighted_sum, 3)}",
            'explanation': (
                f"Pasul 1: Calculăm suma ponderată: Σ(w_i * x_i) + b = "
                f"{self._format_calculation(weights, inputs, bias)} = {round(weighted_sum, 3)}\n\n"
                f"Pasul 2: Aplicăm funcția de activare {activation['name_ro']}: "
                f"{self._get_activation_explanation(activation_type, weighted_sum, output)}"
            ),
            'explanation_ro': (
                f"Pasul 1: Calculăm suma ponderată: Σ(w_i * x_i) + b = "
                f"{self._format_calculation(weights, inputs, bias)} = {round(weighted_sum, 3)}\n\n"
                f"Pasul 2: Aplicăm funcția de activare {activation['name_ro']}: "
                f"{self._get_activation_explanation(activation_type, weighted_sum, output)}"
            ),
            'explanation_en': (
                f"Step 1: Calculate weighted sum: Σ(w_i * x_i) + b = "
                f"{self._format_calculation(weights, inputs, bias)} = {round(weighted_sum, 3)}\n\n"
                f"Step 2: Apply activation function {activation['name']}: "
                f"{self._get_activation_explanation_en(activation_type, weighted_sum, output)}"
            )
        }
        
        question = Question(
            id=str(uuid.uuid4()),
            type=QuestionType.PERCEPTRON,
            text=question_text_ro,
            data={
                'inputs': inputs,
                'weights': weights,
                'bias': bias,
                'num_inputs': num_inputs,
                'activation_function': activation_type,
                'activation_name': activation['name'],
                'activation_name_ro': activation['name_ro'],
                'question_text_en': question_text_en
            },
            correct_answer=correct_answer,
            difficulty=difficulty,
            based_on_example=None
        )
        
        return question

    def _apply_activation(self, activation_type: str, x: float) -> float:
        """
        Aplică funcția de activare pe valoarea x.
        """
        if activation_type == 'relu':
            return max(0, x)
        elif activation_type == 'step':
            return 1.0 if x >= 0 else 0.0
        elif activation_type == 'sigmoid':
            # Evită overflow pentru valori mari
            if x < -500:
                return 0.0
            elif x > 500:
                return 1.0
            return 1 / (1 + math.exp(-x))
        else:
            return x

    def _format_calculation(self, weights: List[float], inputs: List[float], bias: float) -> str:
        """
        Formatează calculul sumei ponderate ca string.
        """
        terms = [f"{w} * {x}" for w, x in zip(weights, inputs)]
        return " + ".join(terms) + f" + {bias}"

    def _get_activation_explanation(self, activation_type: str, weighted_sum: float, output: float) -> str:
        """
        Returnează explicația aplicării funcției de activare în română.
        """
        if activation_type == 'relu':
            if weighted_sum >= 0:
                return f"ReLU({round(weighted_sum, 3)}) = max(0, {round(weighted_sum, 3)}) = {round(output, 3)}"
            else:
                return f"ReLU({round(weighted_sum, 3)}) = max(0, {round(weighted_sum, 3)}) = {round(output, 3)}"
        elif activation_type == 'step':
            if weighted_sum >= 0:
                return f"Step({round(weighted_sum, 3)}) = 1 (deoarece {round(weighted_sum, 3)} >= 0)"
            else:
                return f"Step({round(weighted_sum, 3)}) = 0 (deoarece {round(weighted_sum, 3)} < 0)"
        elif activation_type == 'sigmoid':
            return f"Sigmoid({round(weighted_sum, 3)}) = 1 / (1 + e^(-{round(weighted_sum, 3)})) ≈ {round(output, 3)}"
        return str(output)

    def _get_activation_explanation_en(self, activation_type: str, weighted_sum: float, output: float) -> str:
        """
        Returnează explicația aplicării funcției de activare în engleză.
        """
        if activation_type == 'relu':
            return f"ReLU({round(weighted_sum, 3)}) = max(0, {round(weighted_sum, 3)}) = {round(output, 3)}"
        elif activation_type == 'step':
            if weighted_sum >= 0:
                return f"Step({round(weighted_sum, 3)}) = 1 (since {round(weighted_sum, 3)} >= 0)"
            else:
                return f"Step({round(weighted_sum, 3)}) = 0 (since {round(weighted_sum, 3)} < 0)"
        elif activation_type == 'sigmoid':
            return f"Sigmoid({round(weighted_sum, 3)}) = 1 / (1 + e^(-{round(weighted_sum, 3)})) ≈ {round(output, 3)}"
        return str(output)
