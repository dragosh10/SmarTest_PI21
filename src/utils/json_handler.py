import json
import os
from datetime import datetime
from typing import Dict, Optional

from ..core.models import Question, QuestionType

DATA_DIR = 'data'
QUESTIONS_DIR = os.path.join(DATA_DIR, 'questions')
EVALUATIONS_DIR = os.path.join(DATA_DIR, 'evaluations')

for directory in [DATA_DIR, QUESTIONS_DIR, EVALUATIONS_DIR]:
    os.makedirs(directory, exist_ok=True)


def save_question(question) -> str:
    filename = f"question_{question.id}.json"
    filepath = os.path.join(QUESTIONS_DIR, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(question.to_dict(), f, indent=2, ensure_ascii=False)

    return filepath


def load_question(question_id: str) -> Optional[Question]:
    """Load a question from disk by ID."""
    filename = f"question_{question_id}.json"
    filepath = os.path.join(QUESTIONS_DIR, filename)
    
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Reconstruct Question object
        question = Question(
            id=data['id'],
            type=QuestionType(data['type']),
            text=data['text'],
            data=data['data'],
            correct_answer=data['correct_answer'],
            difficulty=data.get('difficulty', 'medium'),
            based_on_example=data.get('based_on_example'),
            created_at=datetime.fromisoformat(data['created_at'])
        )
        
        return question
    except (KeyError, ValueError, json.JSONDecodeError) as e:
        return None


def save_evaluation(evaluation) -> str:
    filename = f"eval_{evaluation.question_id}.json"
    filepath = os.path.join(EVALUATIONS_DIR, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(evaluation.to_dict(), f, indent=2, ensure_ascii=False)

    return filepath


def load_statistics() -> Dict:
    stats = {
        'total_questions': 0,
        'total_evaluations': 0,
        'average_score': 0.0
    }

    if os.path.exists(QUESTIONS_DIR):
        stats['total_questions'] = len([f for f in os.listdir(QUESTIONS_DIR)
                                        if f.endswith('.json')])

    if os.path.exists(EVALUATIONS_DIR):
        eval_files = [f for f in os.listdir(EVALUATIONS_DIR) if f.endswith('.json')]
        stats['total_evaluations'] = len(eval_files)

        if eval_files:
            scores = []
            for filename in eval_files:
                filepath = os.path.join(EVALUATIONS_DIR, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    eval_data = json.load(f)
                    scores.append(eval_data.get('score', 0))

            stats['average_score'] = sum(scores) / len(scores) if scores else 0

    return stats