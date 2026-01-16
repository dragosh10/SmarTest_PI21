from typing import Dict, Any

def evaluate_minmax_alpha_beta(question_payload: Dict[str, Any], user_answer: Dict[str, Any]) -> Dict[str, Any]:
    correct = question_payload["solution"]

    try:
        user_root_value = int(user_answer.get("root_value"))
        user_visited_leaves = int(user_answer.get("visited_leaves"))
    except Exception:
        return {
            "is_correct": False,
            "message": "Răspunsul trebuie să conțină două numere întregi.",
            "correct_answer": correct,
        }

    is_correct = (
        user_root_value == correct["root_value"]
        and user_visited_leaves == correct["visited_leaves"]
    )

    return {
        "is_correct": is_correct,
        "message": "Corect!" if is_correct else "Incorect.",
        "correct_answer": correct,
        "user_answer": {
            "root_value": user_root_value,
            "visited_leaves": user_visited_leaves,
        },
    }
