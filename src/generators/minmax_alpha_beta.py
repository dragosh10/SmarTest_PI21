import math
import random
from typing import Dict, List, Tuple, Any

# ----------------- REPREZENTAREA ARBORELUI -----------------
# Vom reprezenta fiecare nod printr-un id (int) și un dict:
# tree[node_id] = {
#     "children": [child_id1, child_id2, ...],  # empty list = frunză
#     "value": <int> sau None                    # doar frunzele au value != None
# }


def generate_random_game_tree(
    max_depth: int = 3,
    branching_factor: int = 2,
    leaf_value_range: Tuple[int, int] = (-9, 9),
) -> Tuple[int, Dict[int, Dict[str, Any]]]:
    """
    Generează un arbore de joc random, perfect echilibrat:
    - max_depth = adâncimea maximă (0 = doar rădăcină)
    - branching_factor = câți copii are fiecare nod intern
    - leaf_value_range = interval pentru valorile din frunze
    Returnează: (root_id, tree_dict)
    """
    tree: Dict[int, Dict[str, Any]] = {}
    node_counter = 0

    def build(depth: int) -> int:
        nonlocal node_counter
        node_id = node_counter
        node_counter += 1

        if depth == max_depth:
            # frunză
            value = random.randint(*leaf_value_range)
            tree[node_id] = {"children": [], "value": value}
        else:
            # nod intern
            children = []
            for _ in range(branching_factor):
                child_id = build(depth + 1)
                children.append(child_id)
            tree[node_id] = {"children": children, "value": None}

        return node_id

    root_id = build(0)
    return root_id, tree


# ----------------- MINMAX + ALPHA-BETA -----------------


def minimax_alpha_beta(
    node_id: int,
    tree: Dict[int, Dict[str, Any]],
    maximizing_player: bool,
    alpha: float = -math.inf,
    beta: float = math.inf,
    visited_leaves_counter: List[int] = None,
) -> int:
    """
    Calculează valoarea MinMax cu Alpha-Beta pe arbore.
    Returnează doar valoarea, dar incrementează visited_leaves_counter[0]
    pentru fiecare frunză evaluată efectiv.
    Presupunem parcurgere de la stânga la dreapta.
    """
    if visited_leaves_counter is None:
        visited_leaves_counter = [0]

    node = tree[node_id]
    children = node["children"]

    # Frunză
    if not children:
        visited_leaves_counter[0] += 1
        return node["value"]

    if maximizing_player:
        value = -math.inf
        for child_id in children:
            child_value = minimax_alpha_beta(
                child_id, tree, False, alpha, beta, visited_leaves_counter
            )
            value = max(value, child_value)
            alpha = max(alpha, value)
            if beta <= alpha:
                # tăiere beta
                break
        return value
    else:
        value = math.inf
        for child_id in children:
            child_value = minimax_alpha_beta(
                child_id, tree, True, alpha, beta, visited_leaves_counter
            )
            value = min(value, child_value)
            beta = min(beta, value)
            if beta <= alpha:
                # tăiere alpha
                break
        return value


def solve_minmax_alpha_beta(root_id: int, tree: Dict[int, Dict[str, Any]]) -> Tuple[int, int]:
    """
    Wrapper care întoarce:
    - valoarea din rădăcină
    - numărul de frunze vizitate
    """
    visited_leaves = [0]
    root_value = minimax_alpha_beta(
        root_id, tree, maximizing_player=True, visited_leaves_counter=visited_leaves
    )
    return root_value, visited_leaves[0]


# ----------------- FORMAT PENTRU ÎNTREBARE -----------------


def format_tree_as_text(root_id: int, tree: Dict[int, Dict[str, Any]]) -> str:
    """
    Face o reprezentare text simplă a arborelui: fiecare nod cu copiii săi.
    De exemplu:
    N0 (MAX) -> N1, N2
    N1 (MIN) -> N3, N4
    N3 (frunză) = 5
    ...
    """
    lines: List[str] = []

    # calculăm nivelul fiecărui nod (0 = rădăcină)
    levels: Dict[int, int] = {}

    def dfs(node_id: int, level: int):
        levels[node_id] = level
        for child in tree[node_id]["children"]:
            dfs(child, level + 1)

    dfs(root_id, 0)

    for node_id, node in tree.items():
        level = levels[node_id]
        if not node["children"]:
            # frunză
            lines.append(f"N{node_id} (frunză, nivel {level}) = {node['value']}")
        else:
            player = "MAX" if level % 2 == 0 else "MIN"
            child_str = ", ".join(f"N{cid}" for cid in node["children"])
            lines.append(f"N{node_id} ({player}, nivel {level}) -> {child_str}")

    # sortăm liniile după id, doar ca să arate frumos
    lines.sort()
    return "\n".join(lines)


def generate_minmax_alpha_beta_question() -> dict:
    """
    Generatorul de item pentru noul tip de întrebare.
    Returnează un dict pe care îl poți trimite direct spre frontend.
    """
    root_id, tree = generate_random_game_tree(
        max_depth=3,          # adâncime mică, să fie rezolvabilă de student
        branching_factor=2,   # arbore binar
        leaf_value_range=(-9, 9),
    )

    root_value, visited_leaves = solve_minmax_alpha_beta(root_id, tree)
    tree_text = format_tree_as_text(root_id, tree)

    question_text = (
        "Pentru arborele de joc dat mai jos:\n"
        "Se aplică algoritmul MinMax cu tăiere Alpha–Beta, presupunând parcurgere de la stânga la dreapta.\n"
        "Care este valoarea din rădăcină și câte noduri frunză vor fi vizitate?"
    )

    return {
        "type": "minmax_alpha_beta",
        "question": question_text,
        "data": {
            "root_id": root_id,
            "tree": tree,
        },
        "solution": {
            "root_value": root_value,
            "visited_leaves": visited_leaves,
        },
    }
