from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from io import BytesIO
from typing import Dict, Any, List
import re


def remove_diacritics(text: str) -> str:
    """
    Elimina diacriticele romanesti din text pentru compatibilitate PDF.
    """
    replacements = {
        'ă': 'a', 'Ă': 'A',
        'â': 'a', 'Â': 'A',
        'î': 'i', 'Î': 'I',
        'ș': 's', 'Ș': 'S',
        'ț': 't', 'Ț': 'T',
    }
    
    for diacritic, replacement in replacements.items():
        text = text.replace(diacritic, replacement)
    
    return text


def generate_nash_equilibrium_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip Nash Equilibrium.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_JUSTIFY
    )
    
    # Title
    title = Paragraph(remove_diacritics("Nash Equilibrium - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Difficulty level
    difficulty = question.get('difficulty', 'medium').capitalize()
    diff_text = Paragraph(f"<b>Difficulty Level:</b> {difficulty}", normal_style)
    story.append(diff_text)
    story.append(Spacer(1, 0.2*inch))
    
    # Game matrix
    strategies = question['data']['strategies']
    matrix = question['data']['payoff_matrix']
    
    # Build matrix table
    rows = len(strategies[0])
    cols = len(strategies[1])
    
    # Create table data
    table_data = []
    
    # Header row 1: empty, empty, "Player 2" spanning all strategy columns
    header1 = ['', ''] + ['Player 2'] + [''] * (cols - 1)
    table_data.append(header1)
    
    # Header row 2: empty, empty, strategy labels for Player 2
    header2 = ['', ''] + [remove_diacritics(s) for s in strategies[1]]
    table_data.append(header2)
    
    # Data rows
    for i, row_strategy in enumerate(strategies[0]):
        row = []
        if i == 0:
            row.append('Player 1')
        else:
            row.append('')
        row.append(remove_diacritics(row_strategy))
        
        for j in range(cols):
            p1, p2 = matrix[i][j]
            row.append(f"({p1}, {p2})")
        
        table_data.append(row)
    
    # Create table
    table = Table(table_data, colWidths=[1*inch, 1*inch] + [1.2*inch]*cols)
    
    # Table style
    table_style = TableStyle([
        # Header styling
        ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#dbeafe')),
        ('TEXTCOLOR', (0, 0), (-1, 1), colors.HexColor('#1e40af')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 1), 11),
        
        # Player 1 label column
        ('BACKGROUND', (0, 2), (0, -1), colors.HexColor('#dcfce7')),
        ('TEXTCOLOR', (0, 2), (0, -1), colors.HexColor('#166534')),
        ('FONTNAME', (0, 2), (0, -1), 'Helvetica-Bold'),
        
        # Strategy column
        ('BACKGROUND', (1, 2), (1, -1), colors.HexColor('#f0fdf4')),
        ('TEXTCOLOR', (1, 2), (1, -1), colors.HexColor('#15803d')),
        ('FONTNAME', (1, 2), (1, -1), 'Helvetica-Bold'),
        
        # Data cells
        ('BACKGROUND', (2, 2), (-1, -1), colors.white),
        ('FONTNAME', (2, 2), (-1, -1), 'Courier'),
        ('FONTSIZE', (2, 2), (-1, -1), 10),
        
        # Borders
        ('GRID', (0, 0), (-1, -1), 1.5, colors.HexColor('#1f2937')),
        ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#1f2937')),
        
        # Span Player 2 header
        ('SPAN', (2, 0), (-1, 0)),
        
        # Span Player 1 label
        ('SPAN', (0, 2), (0, -1)),
        
        # Padding
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ])
    
    table.setStyle(table_style)
    story.append(table)
    story.append(Spacer(1, 0.4*inch))
    
    # Questions
    questions_heading = Paragraph(remove_diacritics("Questions:"), heading_style)
    story.append(questions_heading)
    
    questions_list = [
        "1. Does this game have a pure strategy Nash Equilibrium?",
        "2. If yes, identify all pure strategy Nash Equilibria.",
        "3. Justify your answer using the definition of Nash Equilibrium."
    ]
    
    for q in questions_list:
        q_para = Paragraph(remove_diacritics(q), normal_style)
        story.append(q_para)
    
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_minmax_alpha_beta_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip MinMax Alpha-Beta.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_JUSTIFY
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=9,
        fontName='Courier',
        textColor=colors.HexColor('#1f2937'),
        leftIndent=20,
        spaceAfter=6
    )
    
    # Title
    title = Paragraph(remove_diacritics("MinMax with Alpha-Beta Pruning - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Question text
    question_text = remove_diacritics(question.get('text', ''))
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Game tree structure
    tree_heading = Paragraph(remove_diacritics("Game Tree Structure:"), heading_style)
    story.append(tree_heading)
    story.append(Spacer(1, 0.1*inch))
    
    # Format tree data
    # MinMax structure: data = { "kind": "minmax_alpha_beta", "tree": { "root_id": X, "tree": {...} } }
    tree_info = question['data'].get('tree', {})
    root_id = tree_info.get('root_id')
    tree_data = tree_info.get('tree', {})
    
    # Calculate levels for each node
    levels = {}
    def calculate_levels(node_id, level):
        levels[node_id] = level
        node = tree_data.get(str(node_id), {})
        for child_id in node.get('children', []):
            calculate_levels(child_id, level + 1)
    
    if root_id is not None:
        calculate_levels(root_id, 0)
    
    # Sort nodes by level and id for nice display
    sorted_nodes = sorted(tree_data.items(), key=lambda x: (levels.get(int(x[0]), 0), int(x[0])))
    
    # Build tree representation
    for node_id_str, node in sorted_nodes:
        node_id = int(node_id_str)
        level = levels.get(node_id, 0)
        children = node.get('children', [])
        value = node.get('value')
        
        if not children:
            # Leaf node
            line = f"N{node_id} (Leaf, Level {level}) = {value}"
        else:
            # Internal node
            player = "MAX" if level % 2 == 0 else "MIN"
            child_str = ", ".join(f"N{cid}" for cid in children)
            line = f"N{node_id} ({player}, Level {level}) -> {child_str}"
        
        line_para = Paragraph(remove_diacritics(line), code_style)
        story.append(line_para)
    
    story.append(Spacer(1, 0.4*inch))
    
    # Questions
    questions_heading = Paragraph(remove_diacritics("Questions:"), heading_style)
    story.append(questions_heading)
    
    questions_list = [
        "1. What is the value at the root node after applying MinMax with Alpha-Beta pruning?",
        "2. How many leaf nodes will be visited (evaluated) during the algorithm execution?",
        "3. Show your work: indicate which branches are pruned and why."
    ]
    
    for q in questions_list:
        q_para = Paragraph(remove_diacritics(q), normal_style)
        story.append(q_para)
    
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_perceptron_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip Perceptron.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_JUSTIFY
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=10,
        fontName='Courier',
        textColor=colors.HexColor('#1f2937'),
        leftIndent=20,
        spaceAfter=8
    )
    
    # Title
    title = Paragraph(remove_diacritics("Perceptron - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Difficulty level
    difficulty = question.get('difficulty', 'medium').capitalize()
    diff_text = Paragraph(f"<b>Difficulty Level:</b> {difficulty}", normal_style)
    story.append(diff_text)
    story.append(Spacer(1, 0.2*inch))
    
    # Question text
    question_text = remove_diacritics(question.get('text', ''))
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_value_iteration_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip Value Iteration.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_JUSTIFY
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=10,
        fontName='Courier',
        textColor=colors.HexColor('#1f2937'),
        leftIndent=20,
        spaceAfter=8
    )
    
    # Title
    title = Paragraph(remove_diacritics("Value Iteration - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Difficulty level
    difficulty = question.get('difficulty', 'medium').capitalize()
    diff_text = Paragraph(f"<b>Difficulty Level:</b> {difficulty}", normal_style)
    story.append(diff_text)
    story.append(Spacer(1, 0.2*inch))
    
    # Question text
    question_text = remove_diacritics(question.get('text', ''))
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_q_learning_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip Q-Learning.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_JUSTIFY
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=10,
        fontName='Courier',
        textColor=colors.HexColor('#1f2937'),
        leftIndent=20,
        spaceAfter=8
    )
    
    # Title
    title = Paragraph(remove_diacritics("Q-Learning - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Difficulty level
    difficulty = question.get('difficulty', 'medium').capitalize()
    diff_text = Paragraph(f"<b>Difficulty Level:</b> {difficulty}", normal_style)
    story.append(diff_text)
    story.append(Spacer(1, 0.2*inch))
    
    # Question text
    question_text = remove_diacritics(question.get('text', ''))
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_problem_strategy_selection_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip Problem Strategy Selection.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_JUSTIFY
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=10,
        fontName='Courier',
        textColor=colors.HexColor('#1f2937'),
        leftIndent=20,
        spaceAfter=8
    )
    
    # Title
    title = Paragraph(remove_diacritics("Problem Strategy Selection - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Difficulty level
    difficulty = question.get('difficulty', 'medium').capitalize()
    diff_text = Paragraph(f"<b>Difficulty Level:</b> {difficulty}", normal_style)
    story.append(diff_text)
    story.append(Spacer(1, 0.2*inch))
    
    # Problem information
    data = question.get('data', {})
    problem_name = data.get('problem_name_ro', data.get('problem_name', 'Unknown'))
    problem_description = data.get('problem_description_ro', data.get('problem_description', ''))
    instance = data.get('instance', '')
    available_strategies = data.get('available_strategies', [])
    
    # Problem name
    problem_heading = Paragraph(remove_diacritics("Problem:"), heading_style)
    story.append(problem_heading)
    problem_text = Paragraph(remove_diacritics(f"<b>{problem_name}</b>"), normal_style)
    story.append(problem_text)
    if problem_description:
        desc_text = Paragraph(remove_diacritics(problem_description), normal_style)
        story.append(desc_text)
    story.append(Spacer(1, 0.1*inch))
    
    # Instance
    if instance:
        instance_heading = Paragraph(remove_diacritics("Instance:"), heading_style)
        story.append(instance_heading)
        instance_text = Paragraph(remove_diacritics(instance), code_style)
        story.append(instance_text)
        story.append(Spacer(1, 0.1*inch))
    
    # Question text
    question_heading = Paragraph(remove_diacritics("Question:"), heading_style)
    story.append(question_heading)
    question_text = remove_diacritics(question.get('text', ''))
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_backtracking_csp_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Genereaza PDF pentru intrebari de tip Backtracking CSP.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=10,
        alignment=TA_LEFT
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=10,
        fontName='Courier',
        textColor=colors.HexColor('#1f2937'),
        leftIndent=20,
        spaceAfter=8
    )
    
    # Title
    title = Paragraph(remove_diacritics("Backtracking CSP - Practice Question"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Difficulty level
    difficulty = question.get('difficulty', 'medium').capitalize()
    diff_text = Paragraph(f"<b>Difficulty Level:</b> {difficulty}", normal_style)
    story.append(diff_text)
    story.append(Spacer(1, 0.2*inch))
    
    # CSP Problem details
    variables = question['data']['variables']
    domains = question['data']['domains']
    constraints = question['data']['constraints']
    partial_assignment = question['data']['partial_assignment']
    optimization = question['data']['optimization']
    
    # Variables
    var_heading = Paragraph(remove_diacritics("Variables:"), heading_style)
    story.append(var_heading)
    var_text = ", ".join(variables)
    var_para = Paragraph(remove_diacritics(var_text), code_style)
    story.append(var_para)
    story.append(Spacer(1, 0.1*inch))
    
    # Domains
    dom_heading = Paragraph(remove_diacritics("Domains:"), heading_style)
    story.append(dom_heading)
    for var in variables:
        domain = domains.get(var, [])
        domain_str = f"{var}: {domain}"
        dom_para = Paragraph(remove_diacritics(domain_str), code_style)
        story.append(dom_para)
    story.append(Spacer(1, 0.1*inch))
    
    # Constraints
    const_heading = Paragraph(remove_diacritics("Constraints:"), heading_style)
    story.append(const_heading)
    for constraint in constraints:
        var1 = constraint['var1']
        var2 = constraint['var2']
        ctype = constraint['type']
        const_str = f"{var1} {ctype} {var2}"
        const_para = Paragraph(remove_diacritics(const_str), code_style)
        story.append(const_para)
    story.append(Spacer(1, 0.1*inch))
    
    # Partial assignment
    partial_heading = Paragraph(remove_diacritics("Partial Assignment:"), heading_style)
    story.append(partial_heading)
    if partial_assignment:
        for var, val in partial_assignment.items():
            assign_str = f"{var} = {val}"
            assign_para = Paragraph(remove_diacritics(assign_str), code_style)
            story.append(assign_para)
    else:
        none_para = Paragraph("None", code_style)
        story.append(none_para)
    story.append(Spacer(1, 0.1*inch))
    
    # Optimization
    opt_names = {
        'FC': 'Forward Checking (FC)',
        'MRV': 'Minimum Remaining Values (MRV)',
        'AC-3': 'AC-3'
    }
    opt_name = opt_names.get(optimization, optimization)
    opt_heading = Paragraph(remove_diacritics("Optimization:"), heading_style)
    story.append(opt_heading)
    opt_para = Paragraph(remove_diacritics(opt_name), code_style)
    story.append(opt_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Question
    question_heading = Paragraph(remove_diacritics("Question:"), heading_style)
    story.append(question_heading)
    question_text = remove_diacritics(question.get('text', ''))
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Answer space
    answer_heading = Paragraph(remove_diacritics("Your Answer:"), heading_style)
    story.append(answer_heading)
    story.append(Spacer(1, 3*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_question_pdf(question: Dict[str, Any]) -> BytesIO:
    """
    Wrapper function care detecteaza tipul intrebarii si genereaza PDF-ul corespunzator.
    """
    question_type = question.get('type')
    
    # Check for MinMax by looking at data structure
    if isinstance(question.get('data'), dict) and question['data'].get('kind') == 'minmax_alpha_beta':
        return generate_minmax_alpha_beta_pdf(question)
    
    if question_type == 'nash_equilibrium':
        # Verify it's actually Nash (not MinMax stored as Nash)
        if 'strategies' in question.get('data', {}):
            return generate_nash_equilibrium_pdf(question)
        else:
            # It's MinMax stored with Nash type
            return generate_minmax_alpha_beta_pdf(question)
    elif question_type == 'backtracking_csp':
        return generate_backtracking_csp_pdf(question)
    elif question_type == 'problem_strategy_selection':
        return generate_problem_strategy_selection_pdf(question)
    elif question_type == 'q_learning':
        return generate_q_learning_pdf(question)
    elif question_type == 'perceptron':
        return generate_perceptron_pdf(question)
    elif question_type == 'value_iteration':
        return generate_value_iteration_pdf(question)
    else:
        raise ValueError(f"Unknown question type: {question_type}")


def generate_test_pdf(questions: List[Dict[str, Any]]) -> BytesIO:
    """
    Genereaza un PDF cu multiple intrebari (test complet).
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    question_title_style = ParagraphStyle(
        'QuestionTitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#374151'),
        spaceAfter=15,
        spaceBefore=25
    )
    
    # Main title
    title = Paragraph(remove_diacritics("SmarTest - Practice Test"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Test info
    info_text = f"Total Questions: {len(questions)}"
    info_para = Paragraph(f"<b>{info_text}</b>", styles['Normal'])
    story.append(info_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Add each question
    for idx, question in enumerate(questions, 1):
        # Question number and type
        question_type = question.get('type', 'unknown')
        if isinstance(question.get('data'), dict) and question['data'].get('kind') == 'minmax_alpha_beta':
            type_label = "MinMax + Alpha-Beta"
        elif question_type == 'nash_equilibrium':
            type_label = "Nash Equilibrium"
        elif question_type == 'backtracking_csp':
            type_label = "Backtracking CSP"
        elif question_type == 'problem_strategy_selection':
            type_label = "Problem Strategy Selection"
        elif question_type == 'q_learning':
            type_label = "Q-Learning"
        elif question_type == 'perceptron':
            type_label = "Perceptron"
        elif question_type == 'value_iteration':
            type_label = "Value Iteration"
        else:
            type_label = "Unknown"
        
        q_title = Paragraph(
            remove_diacritics(f"Question {idx}: {type_label}"),
            question_title_style
        )
        story.append(q_title)
        
        # Add question content based on type
        if isinstance(question.get('data'), dict) and question['data'].get('kind') == 'minmax_alpha_beta':
            story = add_minmax_content_to_story(story, question, styles)
        elif question_type == 'nash_equilibrium' and 'strategies' in question.get('data', {}):
            story = add_nash_content_to_story(story, question, styles)
        elif question_type == 'backtracking_csp':
            story = add_csp_content_to_story(story, question, styles)
        elif question_type == 'problem_strategy_selection':
            story = add_strategy_selection_content_to_story(story, question, styles)
        elif question_type == 'q_learning':
            story = add_q_learning_content_to_story(story, question, styles)
        elif question_type == 'perceptron':
            story = add_perceptron_content_to_story(story, question, styles)
        elif question_type == 'value_iteration':
            story = add_value_iteration_content_to_story(story, question, styles)
        
        # Add page break after each question (except last)
        if idx < len(questions):
            story.append(PageBreak())
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def add_nash_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari Nash la story."""
    strategies = question['data']['strategies']
    matrix = question['data']['payoff_matrix']
    rows = len(strategies[0])
    cols = len(strategies[1])
    
    # Build matrix table
    table_data = []
    header1 = ['', ''] + ['Player 2'] + [''] * (cols - 1)
    table_data.append(header1)
    header2 = ['', ''] + [remove_diacritics(s) for s in strategies[1]]
    table_data.append(header2)
    
    for i, row_strategy in enumerate(strategies[0]):
        row = []
        if i == 0:
            row.append('Player 1')
        else:
            row.append('')
        row.append(remove_diacritics(row_strategy))
        for j in range(cols):
            p1, p2 = matrix[i][j]
            row.append(f"({p1}, {p2})")
        table_data.append(row)
    
    table = Table(table_data, colWidths=[0.8*inch, 0.8*inch] + [1*inch]*cols)
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#dbeafe')),
        ('TEXTCOLOR', (0, 0), (-1, 1), colors.HexColor('#1e40af')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 1), 10),
        ('BACKGROUND', (0, 2), (0, -1), colors.HexColor('#dcfce7')),
        ('BACKGROUND', (1, 2), (1, -1), colors.HexColor('#f0fdf4')),
        ('BACKGROUND', (2, 2), (-1, -1), colors.white),
        ('FONTNAME', (2, 2), (-1, -1), 'Courier'),
        ('FONTSIZE', (2, 2), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#1f2937')),
        ('SPAN', (2, 0), (-1, 0)),
        ('SPAN', (0, 2), (0, -1)),
    ])
    table.setStyle(table_style)
    story.append(table)
    story.append(Spacer(1, 0.2*inch))
    
    # Add questions
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    questions_heading = Paragraph("<b>Questions:</b>", normal_style)
    story.append(questions_heading)
    
    q1 = Paragraph("1. Does this game have a pure strategy Nash Equilibrium?", normal_style)
    q2 = Paragraph("2. If yes, identify all pure strategy Nash Equilibria.", normal_style)
    q3 = Paragraph("3. Justify your answer using the definition of Nash Equilibrium.", normal_style)
    
    story.append(q1)
    story.append(q2)
    story.append(q3)
    story.append(Spacer(1, 0.2*inch))
    
    return story


def add_minmax_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari MinMax la story."""
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=8,
        fontName='Courier',
        leftIndent=15,
        spaceAfter=4
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    tree_info = question['data'].get('tree', {})
    root_id = tree_info.get('root_id')
    tree_data = tree_info.get('tree', {})
    
    # Add description
    desc = Paragraph(
        "For the game tree below, apply the MinMax algorithm with Alpha-Beta pruning "
        "(left-to-right traversal):",
        normal_style
    )
    story.append(desc)
    story.append(Spacer(1, 0.1*inch))
    
    levels = {}
    def calculate_levels(node_id, level):
        levels[node_id] = level
        node = tree_data.get(str(node_id), {})
        for child_id in node.get('children', []):
            calculate_levels(child_id, level + 1)
    
    if root_id is not None:
        calculate_levels(root_id, 0)
    
    sorted_nodes = sorted(tree_data.items(), key=lambda x: (levels.get(int(x[0]), 0), int(x[0])))
    
    for node_id_str, node in sorted_nodes:
        node_id = int(node_id_str)
        level = levels.get(node_id, 0)
        children = node.get('children', [])
        value = node.get('value')
        
        if not children:
            line = f"N{node_id} (Leaf, Level {level}) = {value}"
        else:
            player = "MAX" if level % 2 == 0 else "MIN"
            child_str = ", ".join(f"N{cid}" for cid in children)
            line = f"N{node_id} ({player}, Level {level}) -> {child_str}"
        
        line_para = Paragraph(remove_diacritics(line), code_style)
        story.append(line_para)
    
    story.append(Spacer(1, 0.2*inch))
    
    # Add questions
    questions_heading = Paragraph("<b>Questions:</b>", normal_style)
    story.append(questions_heading)
    
    q1 = Paragraph("1. What is the value at the root node after applying MinMax with Alpha-Beta pruning?", normal_style)
    q2 = Paragraph("2. How many leaf nodes will be visited (evaluated) during the algorithm execution?", normal_style)
    q3 = Paragraph("3. Show your work: indicate which branches are pruned and why.", normal_style)
    
    story.append(q1)
    story.append(q2)
    story.append(q3)
    story.append(Spacer(1, 0.2*inch))
    
    return story


def add_csp_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari CSP la story."""
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=9,
        fontName='Courier',
        leftIndent=15,
        spaceAfter=6
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    variables = question['data']['variables']
    domains = question['data']['domains']
    constraints = question['data']['constraints']
    partial_assignment = question['data']['partial_assignment']
    optimization = question['data']['optimization']
    
    # Variables
    var_text = "Variables: " + ", ".join(variables)
    story.append(Paragraph(remove_diacritics(var_text), code_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Domains
    story.append(Paragraph("Domains:", code_style))
    for var in variables:
        domain = domains.get(var, [])
        domain_str = f"  {var}: {domain}"
        story.append(Paragraph(remove_diacritics(domain_str), code_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Constraints
    story.append(Paragraph("Constraints:", code_style))
    for constraint in constraints:
        const_str = f"  {constraint['var1']} {constraint['type']} {constraint['var2']}"
        story.append(Paragraph(remove_diacritics(const_str), code_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Partial assignment
    story.append(Paragraph("Partial Assignment:", code_style))
    if partial_assignment:
        for var, val in partial_assignment.items():
            assign_str = f"  {var} = {val}"
            story.append(Paragraph(remove_diacritics(assign_str), code_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Optimization
    opt_names = {'FC': 'Forward Checking (FC)', 'MRV': 'Minimum Remaining Values (MRV)', 'AC-3': 'AC-3'}
    opt_name = opt_names.get(optimization, optimization)
    story.append(Paragraph(f"Optimization: {remove_diacritics(opt_name)}", code_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Add question
    question_heading = Paragraph("<b>Question:</b>", normal_style)
    story.append(question_heading)
    
    question_text = remove_diacritics(question.get('text', ''))
    if not question_text:
        question_text = (
            f"What will be the assignment of the remaining variables if we use "
            f"the Backtracking algorithm with {opt_name} optimization? "
            f"Indicate the complete assignment for all variables (including those already assigned)."
        )
    
    q_para = Paragraph(question_text, normal_style)
    story.append(q_para)
    story.append(Spacer(1, 0.2*inch))
    
    return story


def add_strategy_selection_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari Strategy Selection la story."""
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=9,
        fontName='Courier',
        leftIndent=15,
        spaceAfter=6
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    data = question.get('data', {})
    problem_name = data.get('problem_name_ro', data.get('problem_name', 'Unknown'))
    problem_description = data.get('problem_description_ro', data.get('problem_description', ''))
    instance = data.get('instance', '')
    available_strategies = data.get('available_strategies', [])
    
    # Problem name
    problem_text = f"Problem: <b>{remove_diacritics(problem_name)}</b>"
    story.append(Paragraph(problem_text, normal_style))
    
    if problem_description:
        desc_text = remove_diacritics(problem_description)
        story.append(Paragraph(desc_text, normal_style))
    
    story.append(Spacer(1, 0.1*inch))
    
    # Instance
    if instance:
        story.append(Paragraph("Instance:", code_style))
        instance_text = remove_diacritics(instance)
        story.append(Paragraph(instance_text, code_style))
        story.append(Spacer(1, 0.1*inch))
    
    # Question text
    question_text = remove_diacritics(question.get('text', ''))
    if question_text:
        story.append(Paragraph("<b>Question:</b>", normal_style))
        q_para = Paragraph(question_text, normal_style)
        story.append(q_para)
        story.append(Spacer(1, 0.2*inch))
    
    return story


def add_q_learning_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari Q-Learning la story."""
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    question_text = remove_diacritics(question.get('text', ''))
    if question_text:
        story.append(Paragraph("<b>Question:</b>", normal_style))
        q_para = Paragraph(question_text, normal_style)
        story.append(q_para)
        story.append(Spacer(1, 0.2*inch))
    
    return story


def add_perceptron_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari Perceptron la story."""
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    question_text = remove_diacritics(question.get('text', ''))
    if question_text:
        story.append(Paragraph("<b>Question:</b>", normal_style))
        q_para = Paragraph(question_text, normal_style)
        story.append(q_para)
        story.append(Spacer(1, 0.2*inch))
    
    return story


def add_value_iteration_content_to_story(story: List, question: Dict[str, Any], styles) -> List:
    """Adauga continutul unei intrebari Value Iteration la story."""
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    question_text = remove_diacritics(question.get('text', ''))
    if question_text:
        story.append(Paragraph("<b>Question:</b>", normal_style))
        q_para = Paragraph(question_text, normal_style)
        story.append(q_para)
        story.append(Spacer(1, 0.2*inch))
    
    return story


def generate_test_with_answers_pdf(questions: List[Dict[str, Any]]) -> BytesIO:
    """
    Genereaza un PDF cu multiple intrebari SI raspunsurile lor corecte (answer key).
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    question_title_style = ParagraphStyle(
        'QuestionTitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#374151'),
        spaceAfter=15,
        spaceBefore=25
    )
    
    answer_title_style = ParagraphStyle(
        'AnswerTitle',
        parent=styles['Heading3'],
        fontSize=14,
        textColor=colors.HexColor('#059669'),
        spaceAfter=12,
        spaceBefore=15
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=8
    )
    
    # Main title
    title = Paragraph(remove_diacritics("SmarTest - Practice Test WITH ANSWERS"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Test info
    info_text = f"Total Questions: {len(questions)}"
    info_para = Paragraph(f"<b>{info_text}</b>", styles['Normal'])
    story.append(info_para)
    story.append(Spacer(1, 0.3*inch))
    
    # Add each question with answer
    for idx, question in enumerate(questions, 1):
        # Question number and type
        question_type = question.get('type', 'unknown')
        if isinstance(question.get('data'), dict) and question['data'].get('kind') == 'minmax_alpha_beta':
            type_label = "MinMax + Alpha-Beta"
        elif question_type == 'nash_equilibrium':
            type_label = "Nash Equilibrium"
        elif question_type == 'backtracking_csp':
            type_label = "Backtracking CSP"
        elif question_type == 'problem_strategy_selection':
            type_label = "Problem Strategy Selection"
        elif question_type == 'q_learning':
            type_label = "Q-Learning"
        elif question_type == 'perceptron':
            type_label = "Perceptron"
        elif question_type == 'value_iteration':
            type_label = "Value Iteration"
        else:
            type_label = "Unknown"
        
        q_title = Paragraph(
            remove_diacritics(f"Question {idx}: {type_label}"),
            question_title_style
        )
        story.append(q_title)
        
        # Add question content based on type
        if isinstance(question.get('data'), dict) and question['data'].get('kind') == 'minmax_alpha_beta':
            story = add_minmax_content_to_story(story, question, styles)
        elif question_type == 'nash_equilibrium' and 'strategies' in question.get('data', {}):
            story = add_nash_content_to_story(story, question, styles)
        elif question_type == 'backtracking_csp':
            story = add_csp_content_to_story(story, question, styles)
        elif question_type == 'problem_strategy_selection':
            story = add_strategy_selection_content_to_story(story, question, styles)
        elif question_type == 'q_learning':
            story = add_q_learning_content_to_story(story, question, styles)
        elif question_type == 'perceptron':
            story = add_perceptron_content_to_story(story, question, styles)
        elif question_type == 'value_iteration':
            story = add_value_iteration_content_to_story(story, question, styles)
        
        # Add correct answer
        answer_heading = Paragraph(
            remove_diacritics("CORRECT ANSWER:"),
            answer_title_style
        )
        story.append(answer_heading)
        
        correct_answer = question.get('correct_answer', {})
        
        if isinstance(question.get('data'), dict) and question['data'].get('kind') == 'minmax_alpha_beta':
            # MinMax answer
            root_val = correct_answer.get('root_value', 'N/A')
            visited = correct_answer.get('visited_leaves', 'N/A')
            answer_text = f"Root value: {root_val}<br/>Visited leaves: {visited}"
            story.append(Paragraph(answer_text, normal_style))
            
        elif question_type == 'nash_equilibrium':
            # Nash answer
            has_nash = correct_answer.get('has_pure_nash', False)
            if has_nash:
                equilibria = correct_answer.get('equilibria', [])
                eq_list = []
                for eq in equilibria:
                    strategies = eq.get('strategies', [])
                    payoffs = eq.get('payoffs', [])
                    eq_str = f"({strategies[0]}, {strategies[1]}) with payoffs ({payoffs[0]}, {payoffs[1]})"
                    eq_list.append(eq_str)
                
                answer_text = f"<b>Yes</b>, there are {len(equilibria)} pure strategy Nash equilibrium/equilibria:<br/>"
                answer_text += "<br/>".join([f"- {eq}" for eq in eq_list])
                story.append(Paragraph(remove_diacritics(answer_text), normal_style))
                
                # Add explanation
                explanation = correct_answer.get('explanation', '')
                if explanation:
                    story.append(Spacer(1, 0.1*inch))
                    expl_para = Paragraph(f"<b>Explanation:</b><br/>{remove_diacritics(explanation)}", normal_style)
                    story.append(expl_para)
            else:
                answer_text = "<b>No</b>, there is no pure strategy Nash equilibrium."
                story.append(Paragraph(answer_text, normal_style))
                
        elif question_type == 'backtracking_csp':
            # CSP answer
            assignment = correct_answer.get('assignment', {})
            if assignment:
                answer_text = "<b>Assignment:</b><br/>"
                for var, val in sorted(assignment.items()):
                    answer_text += f"{var} = {val}<br/>"
                story.append(Paragraph(remove_diacritics(answer_text), normal_style))
                
                # Add explanation
                explanation = correct_answer.get('explanation', '')
                if explanation:
                    story.append(Spacer(1, 0.1*inch))
                    expl_para = Paragraph(f"<b>Explanation:</b><br/>{remove_diacritics(explanation)}", normal_style)
                    story.append(expl_para)
                
        elif question_type == 'q_learning':
            # Q-Learning answer
            q_new = correct_answer.get('q_new', 'N/A')
            calculation = correct_answer.get('calculation_ro', correct_answer.get('calculation', ''))
            explanation = correct_answer.get('explanation_ro', correct_answer.get('explanation', ''))
            
            answer_text = f"<b>New Q(s,a) value:</b> {q_new}<br/>"
            if calculation:
                answer_text += f"<b>Calculation:</b><br/>{remove_diacritics(calculation)}<br/>"
            if explanation:
                answer_text += f"<b>Explanation:</b><br/>{remove_diacritics(explanation)}"
            
            story.append(Paragraph(answer_text, normal_style))
                
        elif question_type == 'perceptron':
            # Perceptron answer
            output = correct_answer.get('output', 'N/A')
            weighted_sum = correct_answer.get('weighted_sum', 'N/A')
            calculation = correct_answer.get('calculation_ro', correct_answer.get('calculation', ''))
            explanation = correct_answer.get('explanation_ro', correct_answer.get('explanation', ''))
            
            answer_text = f"<b>Output:</b> {output}<br/>"
            answer_text += f"<b>Weighted Sum:</b> {weighted_sum}<br/>"
            if calculation:
                answer_text += f"<b>Calculation:</b><br/>{remove_diacritics(calculation)}<br/>"
            if explanation:
                answer_text += f"<b>Explanation:</b><br/>{remove_diacritics(explanation)}"
            
            story.append(Paragraph(answer_text, normal_style))
                
        elif question_type == 'value_iteration':
            # Value Iteration answer
            utility = correct_answer.get('utility', 'N/A')
            reward = correct_answer.get('reward', 'N/A')
            gamma = correct_answer.get('gamma', 'N/A')
            max_action = correct_answer.get('max_action', 'N/A')
            calculation = correct_answer.get('calculation_ro', correct_answer.get('calculation', ''))
            explanation = correct_answer.get('explanation_ro', correct_answer.get('explanation', ''))
            
            answer_text = f"<b>U(s):</b> {utility}<br/>"
            answer_text += f"<b>Reward R(s):</b> {reward}<br/>"
            answer_text += f"<b>Discount γ:</b> {gamma}<br/>"
            answer_text += f"<b>Optimal Action:</b> {max_action}<br/>"
            if calculation:
                answer_text += f"<b>Calculation:</b><br/>{remove_diacritics(calculation)}<br/>"
            if explanation:
                answer_text += f"<b>Explanation:</b><br/>{remove_diacritics(explanation)}"
            
            story.append(Paragraph(answer_text, normal_style))
                
        elif question_type == 'problem_strategy_selection':
            # Strategy selection answer
            strategy = correct_answer.get('strategy', 'N/A')
            reasoning = correct_answer.get('reasoning', '')
            reasoning_ro = correct_answer.get('reasoning_ro', reasoning)
            
            answer_text = f"<b>Correct Strategy:</b> {remove_diacritics(strategy)}<br/>"
            if reasoning_ro:
                answer_text += f"<b>Reasoning:</b><br/>{remove_diacritics(reasoning_ro)}"
            
            story.append(Paragraph(answer_text, normal_style))
        
        # Add page break after each question (except last)
        if idx < len(questions):
            story.append(PageBreak())
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

