import re
from typing import Dict, List, Tuple

from ..core.models import Question, Answer, Evaluation


class NashEquilibriumEvaluator:

    def evaluate(self, question: Question, answer: Answer) -> Evaluation:
        correct = question.correct_answer
        user_text = answer.user_answer.lower()

        score = 0.0
        feedback = []
        details = {}

        # 1. Existence (40%)
        existence_score, existence_feedback = self._evaluate_existence(
            user_text, correct['has_pure_nash']
        )
        score += existence_score
        feedback.append(existence_feedback)
        details['existence_correct'] = existence_score == 40

        # 2. Identification (40%)
        if correct['has_pure_nash']:
            identification_score, identification_feedback = self._evaluate_identification(
                user_text,
                correct['equilibria'],
                question.data['strategies']
            )
            score += identification_score
            feedback.append(identification_feedback)
            details['identification_score'] = identification_score
        else:
            # If no Nash exists, identification is not applicable
            identification_score = 0.0
            identification_feedback = "N/A - No equilibria to identify (0/40)"
            feedback.append(identification_feedback)
            details['identification_score'] = 0.0

        # 3. Justification (20%)
        justification_score, justification_feedback = self._evaluate_justification(user_text)
        score += justification_score
        feedback.append(justification_feedback)
        details['justification_score'] = justification_score

        return Evaluation(
            question_id=question.id,
            answer=answer,
            score=round(score, 1),
            feedback=feedback,
            details=details
        )

    def _evaluate_existence(self, user_text: str, has_nash: bool) -> Tuple[float, str]:
        # More flexible patterns for yes
        yes_patterns = [
            r'\byes\b', r'\bexists\b', r'\bhas\b', r'\bthere is\b', r'\bthere are\b',
            r'\bda\b', r'\bexistă\b', r'\bexist\b', r'\bpresent\b', r'\bfound\b',
            r'\bcan find\b', r'\bcan identify\b', r'\bwe have\b', r'\bwe can find\b',
            r'nash.*exist', r'equilibrium.*exist', r'pure.*nash.*exist'
        ]
        
        # More flexible patterns for no
        no_patterns = [
            r'\bno\b', r'\bdoesn\'t\b', r'\bdoes not\b', r'\bnu există\b', 
            r'\bnone\b', r'\bnot exist\b', r'\bno.*nash\b', r'\bno.*equilibrium\b',
            r'\bdoes not exist\b', r'\bdon\'t exist\b', r'\bno pure\b',
            r'\bcannot find\b', r'\bno.*found\b'
        ]
        
        # Check if text mentions Nash equilibrium at all
        mentions_nash = bool(re.search(r'nash.*equilibrium|equilibrium.*nash|pure.*strategy', user_text, re.IGNORECASE))
        
        says_yes = any(re.search(p, user_text, re.IGNORECASE) for p in yes_patterns)
        says_no = any(re.search(p, user_text, re.IGNORECASE) for p in no_patterns)
        
        # Check if they actually identified specific equilibria (not just mentioned the word)
        # Look for strategy pairs like (a, b) or actual equilibrium mentions
        identifies_equilibria = bool(re.search(
            r'\([a-z]\s*[,/]\s*[a-z]\)|equilibrium.*\(|nash.*equilibrium.*\(', 
            user_text, re.IGNORECASE
        ))
        
        if has_nash:
            # Priority: says_no is strongest - if they say no, it's wrong
            if says_no and not says_yes:
                return 0.0, "✗ Incorrectly stated no Nash equilibrium exists (0/40)"
            # They should say yes OR identify equilibria
            elif (says_yes and not says_no) or (identifies_equilibria and not says_no):
                return 40.0, "✓ Correctly identified that pure Nash equilibrium exists (40/40)"
            elif mentions_nash:
                # They mentioned Nash but answer is unclear
                return 20.0, "⚠ Mentioned Nash equilibrium but answer unclear about existence (20/40)"
            else:
                return 0.0, "✗ Did not clearly identify equilibrium existence (0/40)"
        else:
            # No Nash exists
            # Priority: says_yes or identifies_equilibria is strongest - if they say yes, it's wrong
            if (says_yes or identifies_equilibria) and not says_no:
                return 0.0, "✗ Incorrectly stated Nash equilibrium exists (0/40)"
            elif says_no and not says_yes:
                return 40.0, "✓ Correctly identified that no pure Nash equilibrium exists (40/40)"
            elif mentions_nash:
                return 20.0, "⚠ Mentioned Nash equilibrium but answer unclear (20/40)"
            else:
                return 0.0, "✗ Did not clearly state equilibrium existence (0/40)"

    def _evaluate_identification(self, user_text: str,
                                 equilibria: List[Dict],
                                 strategies: List[List[str]]) -> Tuple[float, str]:
        identified = self._extract_equilibria(user_text, strategies)
        correct_positions = set(tuple(eq['position']) for eq in equilibria)
        identified_positions = set(tuple(pos) for pos in identified)

        if not identified_positions:
            return 0.0, "✗ No equilibria identified in answer (0/40)"

        intersection = correct_positions & identified_positions

        if intersection == correct_positions and len(identified_positions) == len(correct_positions):
            return 40.0, "✓ All equilibria correctly identified (40/40)"
        elif intersection:
            score = (len(intersection) / len(correct_positions)) * 40
            return score, f"⚠ Partially correct: {len(intersection)}/{len(correct_positions)} equilibria found ({score:.1f}/40)"
        else:
            return 0.0, "✗ Incorrect equilibria identified (0/40)"

    def _evaluate_justification(self, user_text: str) -> Tuple[float, str]:
        # More comprehensive key terms
        key_terms = [
            r'best response', r'deviate', r'incentive', r'unilateral',
            r'payoff', r'improve', r'maximum', r'optimal', r'maximize',
            r'player\s+1', r'player\s+2', r'player\s+a', r'player\s+b',
            r'strategy', r'strategies', r'cannot improve', r'no incentive',
            r'better', r'worse', r'prefer', r'rational', r'optimal choice',
            r'dominant', r'equilibrium', r'best response', r'best reply'
        ]
        
        # Check for justification patterns
        justification_patterns = [
            r'because', r'since', r'therefore', r'thus', r'hence',
            r'if.*deviate', r'no.*incentive.*deviate', r'cannot.*improve',
            r'best.*response', r'optimal.*strategy', r'payoff.*higher',
            r'player.*chooses', r'both.*players', r'neither.*can.*improve'
        ]
        
        # Count unique terms mentioned
        mentioned_terms = sum(1 for term in key_terms if re.search(term, user_text, re.IGNORECASE))
        justification_found = any(re.search(p, user_text, re.IGNORECASE) for p in justification_patterns)
        
        # Calculate score based on terms and reasoning
        if mentioned_terms >= 5 and justification_found:
            return 20.0, "✓ Excellent justification with game theory concepts and reasoning (20/20)"
        elif mentioned_terms >= 4:
            return 18.0, "✓ Good justification with game theory concepts (18/20)"
        elif mentioned_terms >= 3 and justification_found:
            return 15.0, "✓ Good justification with reasoning (15/20)"
        elif mentioned_terms >= 2:
            return 12.0, "⚠ Adequate justification but could be more thorough (12/20)"
        elif mentioned_terms >= 1:
            return 8.0, "⚠ Minimal justification present (8/20)"
        elif justification_found:
            return 10.0, "⚠ Some reasoning present but lacks game theory terminology (10/20)"
        else:
            return 0.0, "✗ Missing justification with proper game theory terminology (0/20)"

    def _extract_equilibria(self, text: str,
                            strategies: List[List[str]]) -> List[List[int]]:
        found = []
        
        # Normalize strategy names (handle case, spaces, etc.)
        def normalize_strategy(s):
            return re.escape(s.lower().strip())
        
        # Try to find strategy pairs
        for i, s1 in enumerate(strategies[0]):
            for j, s2 in enumerate(strategies[1]):
                s1_norm = normalize_strategy(s1)
                s2_norm = normalize_strategy(s2)
                
                # More flexible patterns
                patterns = [
                    # Direct pairs: (a, b), a/b, a and b, etc.
                    rf'\b{re.escape(s1.lower())}\s*[,/]\s*{re.escape(s2.lower())}\b',
                    rf'\b{re.escape(s2.lower())}\s*[,/]\s*{re.escape(s1.lower())}\b',
                    rf'\({re.escape(s1.lower())}\s*[,/]\s*{re.escape(s2.lower())}\)',
                    rf'\b{re.escape(s1.lower())}\s+and\s+{re.escape(s2.lower())}\b',
                    rf'\b{re.escape(s2.lower())}\s+and\s+{re.escape(s1.lower())}\b',
                    # With strategy word
                    rf'strategy\s+{re.escape(s1.lower())}.*strategy\s+{re.escape(s2.lower())}',
                    rf'strategy\s+{re.escape(s2.lower())}.*strategy\s+{re.escape(s1.lower())}',
                    # Player mentions
                    rf'player\s+1.*{re.escape(s1.lower())}.*player\s+2.*{re.escape(s2.lower())}',
                    rf'player\s+2.*{re.escape(s2.lower())}.*player\s+1.*{re.escape(s1.lower())}',
                    # Original strategy names (case sensitive)
                    rf'{re.escape(s1)}.*{re.escape(s2)}',
                    rf'{re.escape(s2)}.*{re.escape(s1)}',
                ]
                
                # Check if this pair is mentioned
                for pattern in patterns:
                    if re.search(pattern, text, re.IGNORECASE):
                        if [i, j] not in found:
                            found.append([i, j])
                            break
        
        # Also try to extract from matrix positions if mentioned
        # Look for patterns like "row 1, column 2" or "(0,1)" or "position [0,1]"
        position_patterns = [
            r'row\s+(\d+).*col(?:umn)?\s+(\d+)',
            r'position\s*[\[\(]\s*(\d+)\s*[,/]\s*(\d+)\s*[\]\)]',
            r'\((\d+)\s*[,/]\s*(\d+)\)',
            r'\[(\d+)\s*[,/]\s*(\d+)\]'
        ]
        
        for pattern in position_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    row = int(match.group(1))
                    col = int(match.group(2))
                    # Convert to 0-indexed if needed
                    if row > 0 and col > 0:
                        row_idx = row - 1
                        col_idx = col - 1
                    else:
                        row_idx = row
                        col_idx = col
                    
                    if 0 <= row_idx < len(strategies[0]) and 0 <= col_idx < len(strategies[1]):
                        if [row_idx, col_idx] not in found:
                            found.append([row_idx, col_idx])
                except (ValueError, IndexError):
                    continue

        return found