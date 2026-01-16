from PyPDF2 import PdfReader
from io import BytesIO
import re
from typing import Dict, Any, Optional


def extract_text_from_pdf(pdf_file) -> str:
    """
    Extrage textul dintr-un fisier PDF.
    
    Args:
        pdf_file: FileStorage object sau BytesIO buffer
        
    Returns:
        Text extras din PDF
    """
    try:
        # Read PDF
        pdf_reader = PdfReader(pdf_file)
        
        # Extract text from all pages
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


def parse_minmax_answer_from_text(text: str) -> Optional[Dict[str, int]]:
    """
    Extrage valorile pentru MinMax din text.
    Cauta: root value si visited leaves.
    
    Examples:
        "Root value: 5, Visited leaves: 3"
        "root_value = 5, visited_leaves = 3"
        "Valoarea radacinii: 5, Frunze vizitate: 3"
    """
    root_value = None
    visited_leaves = None
    
    # Patterns for root value
    root_patterns = [
        r'root\s*value\s*[:\=]\s*(-?\d+)',
        r'root\s*[:\=]\s*(-?\d+)',
        r'radacin[aă]\s*[:\=]\s*(-?\d+)',
        r'valoare[a]?\s*radacin[iaă]+\s*[:\=]\s*(-?\d+)',
        r'r\s*[:\=]\s*(-?\d+)',
    ]
    
    # Patterns for visited leaves
    leaves_patterns = [
        r'visited\s*leaves\s*[:\=]\s*(\d+)',
        r'frunze\s*vizitate\s*[:\=]\s*(\d+)',
        r'noduri\s*frunz[aă]\s*[:\=]\s*(\d+)',
        r'leaves\s*[:\=]\s*(\d+)',
        r'v\s*[:\=]\s*(\d+)',
    ]
    
    # Try to find root value
    for pattern in root_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            root_value = int(match.group(1))
            break
    
    # Try to find visited leaves
    for pattern in leaves_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            visited_leaves = int(match.group(1))
            break
    
    # If not found with patterns, try to extract first two numbers
    if root_value is None or visited_leaves is None:
        numbers = re.findall(r'-?\d+', text)
        if len(numbers) >= 2:
            if root_value is None:
                root_value = int(numbers[0])
            if visited_leaves is None:
                visited_leaves = int(numbers[1])
    
    if root_value is not None and visited_leaves is not None:
        return {
            "root_value": root_value,
            "visited_leaves": visited_leaves
        }
    
    return None


def extract_answer_from_pdf(pdf_file, question_type: str) -> Any:
    """
    Extrage raspunsul dintr-un PDF in functie de tipul intrebarii.
    
    Args:
        pdf_file: FileStorage object sau BytesIO buffer
        question_type: "nash_equilibrium", "minmax_alpha_beta", "backtracking_csp", "problem_strategy_selection", "q_learning", "perceptron", sau "value_iteration"
        
    Returns:
        - Pentru Nash/CSP/Strategy Selection/Q-Learning/Perceptron/Value Iteration: text string
        - Pentru MinMax: dict cu root_value si visited_leaves
    """
    text = extract_text_from_pdf(pdf_file)
    
    if question_type == "minmax_alpha_beta":
        # Parse MinMax answer
        answer = parse_minmax_answer_from_text(text)
        if answer is None:
            raise ValueError(
                "Could not extract MinMax answer from PDF. "
                "Please ensure your PDF contains 'Root value: X' and 'Visited leaves: Y' "
                "or the values are clearly stated."
            )
        return answer
    else:
        # For Nash and CSP, return the text as-is
        return text

