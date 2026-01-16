from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


class QuestionType(Enum):
    NASH_EQUILIBRIUM = "nash_equilibrium"
    MINMAX_ALPHA_BETA = "minmax_alpha_beta"
    BACKTRACKING_CSP = "backtracking_csp"
    PROBLEM_STRATEGY_SELECTION = "problem_strategy_selection"
    Q_LEARNING = "q_learning"
    PERCEPTRON = "perceptron"
    VALUE_ITERATION = "value_iteration"


@dataclass
class Question:
    id: str
    type: QuestionType
    text: str
    data: Dict[str, Any]
    correct_answer: Dict[str, Any]
    difficulty: str = "medium"
    based_on_example: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'type': self.type.value,
            'text': self.text,
            'data': self.data,
            'correct_answer': self.correct_answer,
            'difficulty': self.difficulty,
            'based_on_example': self.based_on_example,
            'created_at': self.created_at.isoformat()
        }


@dataclass
class Answer:
    question_id: str
    user_answer: str
    submitted_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            'question_id': self.question_id,
            'user_answer': self.user_answer,
            'submitted_at': self.submitted_at.isoformat()
        }


@dataclass
class Evaluation:
    question_id: str
    answer: Answer
    score: float
    feedback: List[str]
    details: Dict[str, Any]
    evaluated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            'question_id': self.question_id,
            'answer': self.answer.to_dict(),
            'score': self.score,
            'feedback': self.feedback,
            'details': self.details,
            'evaluated_at': self.evaluated_at.isoformat()
        }