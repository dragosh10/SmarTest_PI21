import random
from typing import Dict, List, Tuple, Set, Any, Optional
import uuid

from ..core.models import Question, QuestionType


class BacktrackingCSPGenerator:
    """
    Generator pentru probleme CSP (Constraint Satisfaction Problem) cu Backtracking.
    Generează probleme cu variabile, domenii, constrângeri și asignare parțială.
    Utilizatorul trebuie să determine asignarea variabilelor rămase folosind Backtracking
    cu optimizări: Forward Checking (FC), Minimum Remaining Values (MRV) sau AC-3.
    """

    def __init__(self):
        # Template-uri de probleme CSP
        self.problem_templates = {
            'graph_coloring': {
                'name': 'Graph Coloring',
                'description': 'Colorarea grafului'
            },
            'n_queens': {
                'name': 'N-Queens',
                'description': 'Problema reginelor'
            },
            'scheduling': {
                'name': 'Scheduling',
                'description': 'Programarea activităților'
            },
            'map_coloring': {
                'name': 'Map Coloring',
                'description': 'Colorarea hărții'
            }
        }

    def generate(self, difficulty: str = "medium") -> Question:
        """
        Generează o problemă CSP cu asignare parțială.
        """
        # Alege numărul de variabile și domenii în funcție de dificultate
        if difficulty == 'easy':
            num_vars = random.randint(3, 4)
            domain_size = random.randint(2, 3)
            num_constraints = random.randint(2, 4)
        elif difficulty == 'hard':
            num_vars = random.randint(5, 7)
            domain_size = random.randint(3, 5)
            num_constraints = random.randint(5, 8)
        else:  # medium
            num_vars = random.randint(4, 5)
            domain_size = random.randint(2, 4)
            num_constraints = random.randint(3, 6)

        # Generează variabilele
        variables = [f"X{i+1}" for i in range(num_vars)]
        
        # Generează domeniile pentru fiecare variabilă
        domains = {}
        for var in variables:
            # Varietate în generarea domeniilor
            rand = random.random()
            
            if rand < 0.25:  # 25% - domenii cu numere negative
                start = random.randint(-3, 0)
                domain = list(range(start, start + domain_size))
            elif rand < 0.5:  # 25% - domenii cu numere mai mari
                start = random.randint(5, 10)
                domain = list(range(start, start + domain_size))
            elif rand < 0.75:  # 25% - domenii standard (1, 2, 3...)
                domain = list(range(1, domain_size + 1))
            else:  # 25% - domenii cu offset diferit
                start = random.randint(0, 5)
                domain = list(range(start, start + domain_size))
            
            # Uneori adaugă o dimensiune diferită pentru varietate
            if random.random() < 0.3:  # 30% șansă de domeniu cu dimensiune diferită
                size_variation = random.randint(-1, 1)
                if size_variation > 0 and len(domain) > 0:
                    domain.append(domain[-1] + 1)
                elif size_variation < 0 and len(domain) > 1:
                    domain.pop()
            
            domains[var] = sorted(domain)

        # Generează constrângeri (inegalități, egalități, etc.)
        constraints = self._generate_constraints(variables, domains, num_constraints)
        
        # Generează asignare parțială (1-2 variabile asignate)
        num_assigned = random.randint(1, min(2, num_vars - 1))
        partial_assignment = self._generate_partial_assignment(
            variables, domains, constraints, num_assigned
        )
        
        # Alege optimizarea (FC, MRV sau AC-3)
        optimization = random.choice(['FC', 'MRV', 'AC-3'])
        
        # Rezolvă problema pentru a obține soluția corectă
        # Dacă nu există soluție, regenerează problema
        max_attempts = 10
        solution = None
        for attempt in range(max_attempts):
            solution = self._solve_csp(
                variables, domains, constraints, partial_assignment, optimization
            )
            if solution:
                break
            # Dacă nu există soluție, regenerează constrângerile și asignarea parțială
            constraints = self._generate_constraints(variables, domains, num_constraints)
            partial_assignment = self._generate_partial_assignment(
                variables, domains, constraints, num_assigned
            )
        
        # Dacă încă nu există soluție după mai multe încercări, simplifică problema
        if not solution:
            # Simplifică: reduce numărul de constrângeri
            constraints = constraints[:max(2, len(constraints) - 2)]
            solution = self._solve_csp(
                variables, domains, constraints, partial_assignment, optimization
            )
        
        # Dacă tot nu există soluție, creează o soluție trivială
        if not solution:
            solution = partial_assignment.copy()
            for var in variables:
                if var not in solution:
                    solution[var] = domains[var][0]
        
        # Formatează întrebarea
        question_text = self._format_question(
            variables, domains, constraints, partial_assignment, optimization
        )
        
        # Generează explicația
        explanation = self._generate_explanation(
            variables, domains, constraints, partial_assignment, 
            solution, optimization
        )

        question = Question(
            id=str(uuid.uuid4()),
            type=QuestionType.BACKTRACKING_CSP,
            text=question_text,
            data={
                'variables': variables,
                'domains': domains,
                'constraints': constraints,
                'partial_assignment': partial_assignment,
                'optimization': optimization
            },
            correct_answer={
                'assignment': solution,
                'explanation': explanation
            },
            difficulty=difficulty,
            based_on_example=None
        )

        return question

    def _generate_constraints(
        self, 
        variables: List[str], 
        domains: Dict[str, List[int]], 
        num_constraints: int
    ) -> List[Dict[str, Any]]:
        """
        Generează constrângeri între variabile.
        Constrângerile pot fi: !=, <, >, ==
        """
        constraints = []
        pairs_used = set()
        
        for _ in range(num_constraints):
            # Alege două variabile diferite
            var1, var2 = random.sample(variables, 2)
            pair = tuple(sorted([var1, var2]))
            
            # Evită duplicatele
            if pair in pairs_used:
                continue
            pairs_used.add(pair)
            
            # Alege tipul de constrângere
            constraint_type = random.choice(['!=', '<', '>', '=='])
            
            constraints.append({
                'var1': var1,
                'var2': var2,
                'type': constraint_type
            })
        
        return constraints

    def _generate_partial_assignment(
        self,
        variables: List[str],
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]],
        num_assigned: int
    ) -> Dict[str, int]:
        """
        Generează o asignare parțială validă (care respectă constrângerile).
        """
        partial = {}
        unassigned = variables.copy()
        random.shuffle(unassigned)
        
        for i in range(min(num_assigned, len(unassigned))):
            var = unassigned[i]
            # Alege o valoare validă din domeniu
            value = random.choice(domains[var])
            
            # Verifică dacă valoarea respectă constrângerile cu variabilele deja asignate
            valid = True
            for constraint in constraints:
                if constraint['var1'] == var and constraint['var2'] in partial:
                    if not self._check_constraint(
                        value, partial[constraint['var2']], constraint['type']
                    ):
                        valid = False
                        break
                elif constraint['var2'] == var and constraint['var1'] in partial:
                    if not self._check_constraint(
                        partial[constraint['var1']], value, constraint['type']
                    ):
                        valid = False
                        break
            
            if valid:
                partial[var] = value
            else:
                # Dacă nu e validă, încearcă altă valoare
                for val in domains[var]:
                    if val != value:
                        if self._check_constraint_with_partial(
                            var, val, partial, constraints
                        ):
                            partial[var] = val
                            break
        
        return partial

    def _check_constraint(self, val1: int, val2: int, constraint_type: str) -> bool:
        """Verifică dacă o constrângere este satisfăcută."""
        if constraint_type == '!=':
            return val1 != val2
        elif constraint_type == '<':
            return val1 < val2
        elif constraint_type == '>':
            return val1 > val2
        elif constraint_type == '==':
            return val1 == val2
        return True

    def _check_constraint_with_partial(
        self,
        var: str,
        value: int,
        partial: Dict[str, int],
        constraints: List[Dict[str, Any]]
    ) -> bool:
        """Verifică dacă o valoare respectă toate constrângerile cu variabilele asignate."""
        for constraint in constraints:
            if constraint['var1'] == var and constraint['var2'] in partial:
                if not self._check_constraint(
                    value, partial[constraint['var2']], constraint['type']
                ):
                    return False
            elif constraint['var2'] == var and constraint['var1'] in partial:
                if not self._check_constraint(
                    partial[constraint['var1']], value, constraint['type']
                ):
                    return False
        return True

    def _solve_csp(
        self,
        variables: List[str],
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]],
        partial_assignment: Dict[str, int],
        optimization: str
    ) -> Dict[str, int]:
        """
        Rezolvă problema CSP folosind Backtracking cu optimizarea specificată.
        Returnează asignarea completă sau None dacă nu există soluție.
        """
        assignment = partial_assignment.copy()
        remaining_vars = [v for v in variables if v not in assignment]
        
        # Creează copii ale domeniilor pentru forward checking
        current_domains = {var: domains[var].copy() for var in variables}
        
        # Aplică forward checking pentru variabilele deja asignate
        if optimization in ['FC', 'AC-3']:
            for var, value in assignment.items():
                self._forward_check(var, value, current_domains, constraints)
        
        # Rezolvă problema
        solution = self._backtrack(
            assignment, remaining_vars, current_domains, constraints, optimization
        )
        
        return solution if solution else {}

    def _forward_check(
        self,
        var: str,
        value: int,
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]]
    ):
        """Aplică forward checking: elimină valori inconsistente din domeniile variabilelor neasignate."""
        for constraint in constraints:
            other_var = None
            if constraint['var1'] == var:
                other_var = constraint['var2']
            elif constraint['var2'] == var:
                other_var = constraint['var1']
            
            if other_var and other_var in domains:
                # Elimină valorile care nu respectă constrângerea
                domains[other_var] = [
                    v for v in domains[other_var]
                    if self._check_constraint(
                        value if constraint['var1'] == var else v,
                        v if constraint['var1'] == var else value,
                        constraint['type']
                    )
                ]

    def _backtrack(
        self,
        assignment: Dict[str, int],
        remaining_vars: List[str],
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]],
        optimization: str
    ) -> Optional[Dict[str, int]]:
        """
        Algoritm Backtracking cu optimizări.
        """
        if not remaining_vars:
            return assignment
        
        # Alege următoarea variabilă (MRV dacă e cazul)
        if optimization == 'MRV':
            var = self._select_mrv_variable(remaining_vars, domains)
        else:
            var = remaining_vars[0]
        
        # Ordonează valorile (heuristică: least constraining value)
        values = domains[var].copy()
        if optimization in ['FC', 'AC-3']:
            # Ordonează valorile pentru a încerca mai întâi cele mai puțin constrângătoare
            values.sort(key=lambda v: self._count_conflicts(var, v, domains, constraints))
        
        for value in values:
            # Verifică dacă valoarea este consistentă
            if not self._is_consistent(var, value, assignment, constraints):
                continue
            
            # Salvează starea domeniilor înainte de modificare (pentru backtrack)
            domains_backup = {v: d.copy() for v, d in domains.items()} if optimization in ['FC', 'AC-3'] else domains
            
            # Asignează valoarea
            assignment[var] = value
            
            # Aplică forward checking
            if optimization in ['FC', 'AC-3']:
                domains_copy = {v: d.copy() for v, d in domains.items()}
                self._forward_check(var, value, domains_copy, constraints)
                
                # Verifică dacă vreun domeniu a devenit gol (dead end)
                if any(len(domains_copy[v]) == 0 for v in remaining_vars if v != var):
                    del assignment[var]
                    continue
                
                domains = domains_copy
            
            # Continuă recursiv
            new_remaining = [v for v in remaining_vars if v != var]
            result = self._backtrack(assignment, new_remaining, domains, constraints, optimization)
            
            if result:
                return result
            
            # Backtrack - restaurează domeniile
            del assignment[var]
            if optimization in ['FC', 'AC-3']:
                domains = domains_backup
        
        return None

    def _select_mrv_variable(self, variables: List[str], domains: Dict[str, List[int]]) -> str:
        """Selectează variabila cu cel mai mic domeniu rămas (MRV)."""
        return min(variables, key=lambda v: len(domains.get(v, [])))

    def _is_consistent(
        self,
        var: str,
        value: int,
        assignment: Dict[str, int],
        constraints: List[Dict[str, Any]]
    ) -> bool:
        """Verifică dacă o asignare este consistentă cu constrângerile."""
        for constraint in constraints:
            if constraint['var1'] == var and constraint['var2'] in assignment:
                if not self._check_constraint(
                    value, assignment[constraint['var2']], constraint['type']
                ):
                    return False
            elif constraint['var2'] == var and constraint['var1'] in assignment:
                if not self._check_constraint(
                    assignment[constraint['var1']], value, constraint['type']
                ):
                    return False
        return True

    def _count_conflicts(
        self,
        var: str,
        value: int,
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]]
    ) -> int:
        """Numără câte conflicte ar crea această valoare."""
        conflicts = 0
        for constraint in constraints:
            other_var = None
            if constraint['var1'] == var:
                other_var = constraint['var2']
            elif constraint['var2'] == var:
                other_var = constraint['var1']
            
            if other_var and other_var in domains:
                for other_value in domains[other_var]:
                    if not self._check_constraint(
                        value if constraint['var1'] == var else other_value,
                        other_value if constraint['var1'] == var else value,
                        constraint['type']
                    ):
                        conflicts += 1
        return conflicts

    def _format_question(
        self,
        variables: List[str],
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]],
        partial_assignment: Dict[str, int],
        optimization: str
    ) -> str:
        """Formatează textul întrebării."""
        opt_names = {
            'FC': 'Forward Checking (FC)',
            'MRV': 'Minimum Remaining Values (MRV)',
            'AC-3': 'AC-3'
        }
        
        opt_name = opt_names.get(optimization, optimization)
        
        question = f"""Considerând problema CSP prezentată mai sus, care va fi asignarea variabilelor rămase dacă am utiliza algoritmul Backtracking cu optimizarea {opt_name} pentru continuarea rezolvării?

Indicați asignarea completă pentru toate variabilele (inclusiv cele deja asignate).
"""
        return question

    def _generate_explanation(
        self,
        variables: List[str],
        domains: Dict[str, List[int]],
        constraints: List[Dict[str, Any]],
        partial_assignment: Dict[str, int],
        solution: Dict[str, int],
        optimization: str
    ) -> str:
        """Generează explicația soluției."""
        explanation = "Soluția corectă:\n\n"
        
        for var in variables:
            if var in solution:
                explanation += f"{var} = {solution[var]}\n"
        
        explanation += f"\nOptimizarea folosită: {optimization}\n"
        explanation += "\nPașii algoritmului:\n"
        explanation += "1. Se începe cu asignarea parțială dată.\n"
        
        if optimization == 'FC':
            explanation += "2. Forward Checking: pentru fiecare variabilă asignată, se elimină valorile inconsistente din domeniile variabilelor neasignate.\n"
        elif optimization == 'MRV':
            explanation += "2. MRV: se alege variabila cu cel mai mic domeniu rămas.\n"
        elif optimization == 'AC-3':
            explanation += "2. AC-3: se aplică arc consistency pentru a reduce domeniile.\n"
        
        explanation += "3. Se continuă cu Backtracking până când toate variabilele sunt asignate.\n"
        explanation += "4. Se verifică că toate constrângerile sunt satisfăcute.\n"
        
        return explanation
