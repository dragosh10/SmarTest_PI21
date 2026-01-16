# SmarTest - Platformă de Pregătire pentru Examene

**SmarTest** este o platformă web pentru pregătirea la examene în domeniul inteligenței artificiale și al teoriei jocurilor. Aplicația generează automat întrebări practice și evaluează răspunsurile utilizatorilor, oferind feedback detaliat și progresiv.

## 📚 Funcționalități

Platforma suportă șapte tipuri principale de întrebări:

### 1. **Nash Equilibrium** 
Identificarea echilibrelor Nash pure în jocuri în formă normală.

### 2. **MinMax cu Alpha-Beta Pruning**
Calcularea valorii rădăcinii și a numărului de frunze vizitate folosind algoritmul MinMax cu tăiere Alpha-Beta.

### 3. **Backtracking CSP (Constraint Satisfaction Problem)**
Rezolvarea problemelor CSP folosind algoritmul Backtracking cu optimizări (Forward Checking, MRV, AC-3).

### 4. **Problem Strategy Selection**
Selectarea celei mai potrivite strategii de rezolvare pentru probleme precum N-Queens, Generalized Hanoi, Graph Coloring, Knight's Tour.

### 5. **Q-Learning**
Calcularea noii valori Q(s,a) folosind algoritmul Q-Learning cu actualizare Bellman.

### 6. **Perceptron**
Calcularea ieșirii unui neuron artificial (Perceptron) cu diferite funcții de activare (ReLU, Treaptă, Sigmoidă).

### 7. **Value Iteration**
Calcularea utilității unei stări folosind algoritmul Value Iteration pentru MDP (Markov Decision Process).

---

## 🎮 Moduri de Utilizare

### **Single Question Mode**
- Generează o singură întrebare
- Permite răspunsul și evaluarea imediată
- Ideal pentru exersare rapidă

### **Test Mode**
- Generează un set de întrebări (1-6 întrebări)
- Permite navigare între întrebări (Previous/Next)
- Afișează rezultate finale cu scor mediu
- Ideal pentru simularea unui examen

---

## 📊 Niveluri de Dificultate

Fiecare tip de întrebare suportă trei niveluri de dificultate:

### **Easy (Ușor)**
- **Nash**: Doar matrice 2x2, valori simple (-2 la 5)
- **MinMax**: Arbori mici, valori simple
- **CSP**: 3-4 variabile, domenii mici (2-3 valori)
- **Strategy Selection**: Problema cu instanță simplă
- **Q-Learning**: Valori simple, calcule ușoare
- **Perceptron**: 2 intrări, valori simple
- **Value Iteration**: 2 stări vecine, valori simple

### **Medium (Mediu)**
- **Nash**: Matrice 2x2 sau 2x3, valori moderate (-3 la 7)
- **MinMax**: Arbori medii, valori moderate
- **CSP**: 4-5 variabile, domenii moderate (2-4 valori)
- **Strategy Selection**: Problema cu instanță moderată
- **Q-Learning**: Valori moderate
- **Perceptron**: 3 intrări, valori moderate
- **Value Iteration**: 3 stări vecine, valori moderate

### **Hard (Dificil)**
- **Nash**: Până la matrice 3x3, valori complexe (-5 la 10)
- **MinMax**: Arbori mai mari, valori complexe
- **CSP**: 5-7 variabile, domenii complexe (3-5 valori)
- **Strategy Selection**: Problema cu instanță complexă
- **Q-Learning**: Valori complexe
- **Perceptron**: 4-6 intrări, valori complexe
- **Value Iteration**: 4-6 stări vecine, valori complexe

---

## 🔍 Cum Funcționează Generarea Întrebărilor

### **1. Nash Equilibrium**

#### Proces de Generare:
1. **Selectare dificultate** → determină dimensiunile matricei (2x2, 2x3, 3x3)
2. **Alegere tip joc**:
   - 50-80% jocuri aleatoare (în funcție de dificultate)
   - 20-50% jocuri clasice (Prisoner's Dilemma, Stag Hunt, Chicken, Matching Pennies)
3. **Generare matrice payoff**:
   - Jocuri clasice: folosește structuri matematice specifice
   - Jocuri aleatoare: generează valori random în intervalul corespunzător dificultății
4. **Calcul echilibre Nash pure**:
   - Verifică pentru fiecare poziție dacă este best response pentru ambele jucători
5. **Formatare întrebare**:
   - Creează reprezentarea vizuală a matricei
   - Formulează întrebările standard

#### Structura Întrebării:
```
1. Există echilibru Nash în strategii pure?
2. Dacă da, identificați toate echilibrele Nash pure.
3. Justificați răspunsul folosind definiția echilibrului Nash.
```

#### Explicația Corectă:
- Pentru fiecare echilibru găsit, explică:
  - Analiza pentru Player 1 (payoff curent vs alternative)
  - Analiza pentru Player 2
  - Concluzia că ambele jucători joacă best response

---

### **2. MinMax cu Alpha-Beta Pruning**

#### Proces de Generare:
1. **Generare arbore de joc**:
   - Adâncime: 3 nivele (configurabil)
   - Factor de ramificare: 2 (arbore binar)
   - Valori frunze: interval (-9, 9)
2. **Rezolvare cu MinMax + Alpha-Beta**:
   - Parcurgere de la stânga la dreapta
   - Aplicare tăiere Alpha-Beta
   - Numărare frunze vizitate efectiv
3. **Formatare întrebare**:
   - Afișează structura arborelui
   - Cere valoarea rădăcinii și numărul de frunze vizitate

#### Structura Întrebării:
```
Pentru arborele de joc dat:
- Se aplică algoritmul MinMax cu tăiere Alpha-Beta
- Parcurgere de la stânga la dreapta
- Care este valoarea din rădăcină?
- Câte noduri frunză vor fi vizitate?
```

#### Răspunsul Corect:
- `root_value`: valoarea calculată în rădăcină
- `visited_leaves`: numărul de frunze evaluate efectiv (după tăiere)

---

### **3. Backtracking CSP**

#### Proces de Generare:
1. **Generare variabile**:
   - Număr variabile: 3-7 (în funcție de dificultate)
   - Nume: X1, X2, X3, ...
2. **Generare domenii**:
   - **Varietate**: 25% numere negative, 25% numere mari, 25% standard, 25% offset diferit
   - Exemple: `[-2, -1, 0]`, `[5, 6, 7]`, `[1, 2, 3]`, `[0, 1, 2]`
   - Dimensiune: 2-5 valori (în funcție de dificultate)
3. **Generare constrângeri**:
   - Tipuri: `!=`, `<`, `>`, `==`
   - Număr: 2-8 constrângeri (în funcție de dificultate)
   - Evită duplicate între aceleași perechi de variabile
4. **Generare asignare parțială**:
   - 1-2 variabile deja asignate
   - Asignarea respectă constrângerile existente
5. **Selectare optimizare**:
   - Aleatoriu: **FC** (Forward Checking), **MRV** (Minimum Remaining Values), sau **AC-3**
6. **Rezolvare problema**:
   - Aplică Backtracking cu optimizarea aleasă
   - Obține soluția completă corectă
   - Dacă nu există soluție, regenerează problema (max 10 încercări)

#### Structura Întrebării:
```
Considerând problema CSP prezentată mai sus:
- Variabile: X1, X2, X3
- Domenii: X1: [1,2,3], X2: [1,2,3,4], X3: [1,2,3]
- Constrângeri: X3 == X2, X1 < X3
- Asignare parțială: X2 = 2, X3 = 2
- Optimizare: Forward Checking (FC)

Care va fi asignarea variabilelor rămase?
Indicați asignarea completă pentru toate variabilele.
```

#### Optimizări Suportate:

**Forward Checking (FC)**:
- La fiecare asignare, elimină valori inconsistente din domeniile variabilelor neasignate
- Detectează dead-ends mai devreme

**Minimum Remaining Values (MRV)**:
- Alege variabila cu cel mai mic domeniu rămas
- Reduce branching factor

**AC-3 (Arc Consistency)**:
- Aplică arc consistency pentru a reduce domeniile
- Similar cu FC dar mai agresiv

---

## 🎯 Cum se Determină Răspunsurile Corecte

Programul **calculează automat** răspunsurile corecte pentru fiecare întrebare generată. Iată cum funcționează pentru fiecare tip:

### **1. Nash Equilibrium**

#### Calcularea Echilibrelor Nash:
Programul verifică **fiecare poziție** din matricea de payoff pentru a determina dacă este echilibru Nash:

```python
Pentru fiecare poziție (i, j) în matrice:
    1. Calculează best response pentru Player 1 (dată strategia j a Player 2):
       - Găsește payoff-ul maxim pe coloana j
       - p1_best = max([matrix[k][j][0] for k in rows])
    
    2. Calculează best response pentru Player 2 (dată strategia i a Player 1):
       - Găsește payoff-ul maxim pe linia i
       - p2_best = max([matrix[i][k][1] for k in cols])
    
    3. Verifică dacă poziția (i, j) este echilibru:
       - Dacă payoff-ul Player 1 == p1_best ȘI
       - Dacă payoff-ul Player 2 == p2_best
       - ATUNCI (i, j) este echilibru Nash pur
```

**Exemplu:**
```
Matrice:
        Player 2
         a    b
Player 1 a [2,2] [-3,5]
         b [5,-3] [0,0]

Pentru (a, a): 
- Player 1: best response = max(2, 5) = 5 ≠ 2 → NU este echilibru
- Player 2: best response = max(2, -3) = 2 = 2 → Player 2 e OK

Pentru (b, a):
- Player 1: best response = max(2, 5) = 5 = 5 ✓
- Player 2: best response = max(2, -3) = 2 ≠ -3 → NU este echilibru

Rezultat: Nu există echilibru Nash pur în acest exemplu.
```

**Răspunsul corect** este stocat în `question.correct_answer`:
- `has_pure_nash`: boolean (există sau nu)
- `equilibria`: listă cu toate echilibrele găsite
- `explanation`: explicație detaliată pentru fiecare echilibru

---

### **2. MinMax cu Alpha-Beta Pruning**

#### Calcularea Valorii Rădăcinii:
Programul **simulează algoritmul MinMax cu Alpha-Beta** pe arborele generat:

```python
def minimax_alpha_beta(node, maximizing, alpha, beta):
    Dacă nodul este frunză:
        visited_leaves++  # Numără frunza vizitată
        return node.value
    
    Dacă maximizing:
        value = -infinity
        Pentru fiecare copil:
            child_value = minimax_alpha_beta(copil, False, alpha, beta)
            value = max(value, child_value)
            alpha = max(alpha, value)
            Dacă beta <= alpha:
                break  # Tăiere beta
        return value
    Altfel (minimizing):
        value = +infinity
        Pentru fiecare copil:
            child_value = minimax_alpha_beta(copil, True, alpha, beta)
            value = min(value, child_value)
            beta = min(beta, value)
            Dacă beta <= alpha:
                break  # Tăiere alpha
        return value
```

**Proces:**
1. Parcurge arborele de la stânga la dreapta
2. Aplică tăiere Alpha-Beta când `beta <= alpha`
3. Numără doar frunzele **efectiv vizitate** (nu cele tăiate)
4. Returnează valoarea calculată în rădăcină

**Răspunsul corect** este stocat în `question.correct_answer`:
- `root_value`: valoarea finală din rădăcină
- `visited_leaves`: numărul exact de frunze evaluate

---

### **3. Backtracking CSP**

#### Rezolvarea Problemei CSP:
Programul **rezolvă efectiv problema CSP** folosind algoritmul Backtracking cu optimizarea specificată:

```python
def solve_csp(variables, domains, constraints, partial_assignment, optimization):
    1. Pornește cu asignarea parțială dată
    
    2. Aplică optimizarea:
       - FC/AC-3: Forward checking pentru variabilele deja asignate
       - MRV: Selectează variabila cu cel mai mic domeniu
    
    3. Backtracking recursiv:
       Pentru fiecare variabilă neasignată:
           Pentru fiecare valoare din domeniu:
               Dacă valoarea este consistentă cu constrângerile:
                   Asignează valoarea
                   Aplică forward checking (dacă FC/AC-3)
                   Continuă recursiv
                   Dacă găsește soluție: return
                   Altfel: backtrack (șterge asignarea)
       
    4. Returnează soluția completă sau None
```

**Proces detaliat:**

**Forward Checking (FC):**
- La fiecare asignare, elimină valori inconsistente din domeniile variabilelor neasignate
- Dacă un domeniu devine gol → dead end, backtrack

**Minimum Remaining Values (MRV):**
- Alege variabila cu cel mai mic domeniu rămas
- Reduce branching factor

**AC-3:**
- Aplică arc consistency mai agresiv
- Similar cu FC dar mai complet

**Exemplu:**
```
Variabile: X1, X2, X3
Domenii: X1:[1,2,3], X2:[1,2,3,4], X3:[1,2,3]
Constrângeri: X3 == X2, X1 < X3
Asignare parțială: X2 = 2, X3 = 2

Rezolvare:
1. X2 = 2, X3 = 2 (deja asignate)
2. Forward Checking: X1 trebuie să fie < 2, deci X1 ∈ [1]
3. Asignează X1 = 1
4. Verifică constrângeri: X1 < X3 → 1 < 2 ✓
5. Soluție: {X1: 1, X2: 2, X3: 2}
```

**Răspunsul corect** este stocat în `question.correct_answer`:
- `assignment`: dict cu asignarea completă pentru toate variabilele
- `explanation`: explicație pas cu pas a algoritmului

**Garantie:**
- Programul încearcă până la 10 ori să genereze o problemă cu soluție
- Dacă nu găsește soluție, simplifică problema (reduce constrângeri)
- Dacă tot nu găsește, creează o soluție trivială (garantează că există soluție)

---

### **De ce este important?**

1. **Corectitudine**: Programul calculează răspunsurile corecte folosind algoritmi standard, nu valori hardcodate
2. **Varietate**: Fiecare întrebare are o soluție unică calculată dinamic
3. **Validare**: Soluțiile sunt verificate matematic/algoritmic
4. **Transparență**: Utilizatorul primește explicații detaliate despre cum s-a ajuns la soluție

---

## ✅ Cum Funcționează Evaluarea Răspunsurilor

### **1. Nash Equilibrium**

#### Proces de Evaluare:
1. **Existență (40% din scor)**:
   - Caută în text pattern-uri pentru "yes/no", "exists", "nu există"
   - Verifică dacă utilizatorul a identificat corect existența echilibrului

2. **Identificare (40% din scor)**:
   - Extrage perechi de strategii din text: `(a, b)`, `(Left, Right)`, etc.
   - Compară cu echilibrele corecte
   - Scor proporțional: dacă găsește 2/3 echilibre → 26.7/40

3. **Justificare (20% din scor)**:
   - Caută termeni cheie: "best response", "deviate", "incentive", "payoff"
   - Verifică prezența raționamentului logic
   - Scor bazat pe numărul de concepte menționate

#### Feedback:
- ✓ Corect / ✗ Incorect / ⚠ Parțial corect
- Detalii despre ce parte este corectă/greșită

---

### **2. MinMax Alpha-Beta**

#### Proces de Evaluare:
1. **Extragere valori**:
   - `root_value`: număr întreg
   - `visited_leaves`: număr întreg

2. **Comparare**:
   - Verifică dacă ambele valori sunt corecte
   - Scor: 100% dacă ambele corecte, 0% altfel

#### Feedback:
- ✓ Corect dacă ambele valori sunt exacte
- ✗ Incorect dacă oricare valoare este greșită
- Afișează valorile corecte pentru comparație

---

### **3. Backtracking CSP**

#### Proces de Evaluare:
1. **Extragere asignare din text**:
   - Folosește regex pentru pattern-uri: `X1 = 2`, `X1=2`, `X1: 2`
   - Suportă format listă: `X1, X2, X3 = 1, 2, 3`
   - Case-insensitive

2. **Verificare completitudine (0% dacă lipsește variabilă)**:
   - Verifică dacă toate variabilele sunt prezente
   - Dacă lipsește o variabilă → scor 0

3. **Comparare cu soluția corectă**:
   - Numără câte variabile sunt corecte
   - Scor proporțional: `(variabile_corecte / total_variabile) * 100`
   - Exemple:
     - 3/3 corecte → 100%
     - 2/3 corecte → 66.7%
     - 1/3 corecte → 33.3%

4. **Verificare menționare optimizare** (bonus, nu afectează scorul):
   - Caută keywords: "forward checking", "MRV", "AC-3"
   - Feedback informativ

#### Feedback:
- ✓ Toate variabilele corecte (X/Y) (100/100)
- ⚠ Doar X/Y variabile corecte (scor/100)
- ✗ Nu toate variabilele asignate (0/100)

---

## 🏗️ Structura Proiectului

```
SmarTest/
├── src/                          # Backend Python
│   ├── api/
│   │   └── app.py               # Flask API endpoints
│   ├── core/
│   │   └── models.py            # Modele: Question, Answer, Evaluation
│   ├── generators/              # Generatori de întrebări
│   │   ├── nash_generator.py
│   │   ├── minmax_alpha_beta.py
│   │   └── backtracking_csp.py
│   ├── evaluators/              # Evaluatori de răspunsuri
│   │   ├── nash_evaluator.py
│   │   ├── minmax_alpha_beta.py
│   │   └── backtracking_csp.py
│   └── utils/
│       └── json_handler.py     # Stocare persistentă
├── frontend/                     # Frontend React
│   └── src/
│       ├── App.js               # Router principal
│       ├── NashEquilibriumApp.jsx
│       ├── MinMaxAlphaBetaApp.jsx
│       └── BacktrackingCSPApp.jsx
├── data/                         # Stocare persistentă
│   ├── questions/               # Întrebări generate (JSON)
│   └── evaluations/            # Evaluări răspunsuri (JSON)
└── docs/                        # Documentație
```

---

## 🚀 Instalare și Rulare

### **Cerințe:**
- Python 3.8+
- Node.js 14+
- npm sau yarn

### **Backend:**

```bash
# 1. Creează virtual environment
py -m venv venv

# 2. Activează virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Instalează dependențele (doar prima dată)
pip install -r requirements.txt

# 4. Rulează backend-ul
py run_backend.py
```

Backend-ul rulează pe `http://localhost:5000`

### **Frontend:**

```bash
# 1. Navighează în directorul frontend
cd frontend

# 2. Instalează dependențele (doar prima dată)
npm install

# 3. Rulează frontend-ul
npm start
```

Frontend-ul rulează pe `http://localhost:3000`

---

## 📝 API Endpoints

### **POST /api/questions/generate**
Generează o nouă întrebare.

**Request:**
```json
{
  "type": "nash_equilibrium" | "minmax_alpha_beta" | "backtracking_csp" | "problem_strategy_selection" | "q_learning" | "perceptron" | "value_iteration",
  "difficulty": "easy" | "medium" | "hard"
}
```

**Response:**
```json
{
  "id": "uuid",
  "type": "nash_equilibrium",
  "text": "Question text...",
  "data": {
    "strategies": [...],
    "payoff_matrix": [...]
  },
  "difficulty": "medium"
}
```

### **POST /api/evaluate**
Evaluează un răspuns.

**Request:**
```json
{
  "question_id": "uuid",
  "answer": "User answer text..." // sau obiect pentru MinMax
}
```

**Response:**
```json
{
  "score": 85.5,
  "feedback": ["✓ ...", "⚠ ..."],
  "details": {...},
  "correct_answer": {...}
}
```

### **GET /api/health**
Verifică statusul serverului.

---

## 🎯 Exemple de Utilizare

### **Nash Equilibrium - Single Question**
1. Selectează "Nash Equilibrium" din meniu
2. Alege dificultatea (Easy/Medium/Hard)
3. Click "Generate New Question"
4. Analizează matricea de payoff
5. Scrie răspunsul: "Yes, there is a pure Nash equilibrium. The equilibria are (a, a) and (b, b)..."
6. Click "Submit Answer"
7. Vezi scorul și feedback-ul

### **CSP - Test Mode**
1. Selectează "Backtracking CSP" din meniu
2. Alege "Test Mode"
3. Selectează numărul de întrebări (1-6)
4. Alege dificultatea
5. Click "Generate Test"
6. Răspunde la fiecare întrebare
7. Navighează cu Previous/Next
8. La final, vezi rezultatele și scorul mediu

---

## 🔧 Tehnologii Utilizate

### **Backend:**
- **Flask**: Framework web Python
- **NumPy**: Calcule matematice pentru matrice
- **Python Standard Library**: Regex, UUID, etc.

### **Frontend:**
- **React**: Framework UI
- **Tailwind CSS**: Stilizare (via CDN)
- **Fetch API**: Comunicare cu backend

### **Stocare:**
- **JSON Files**: Stocare persistentă întrebări și evaluări
- **LRU Cache**: Cache în memorie pentru performanță

---

## 📚 Concepte Teoretice Acoperite

### **Teoria Jocurilor:**
- Echilibru Nash în strategii pure
- Best response
- Payoff matrices
- Jocuri clasice (Prisoner's Dilemma, Stag Hunt, etc.)

### **Algoritmi de Căutare:**
- MinMax algorithm
- Alpha-Beta pruning
- Parcurgere arbori de joc

### **Constraint Satisfaction:**
- Backtracking algorithm
- Forward Checking
- Minimum Remaining Values (MRV)
- Arc Consistency (AC-3)
- Constraint propagation

---

## 🎓 Utilizare pentru Pregătire

### **Recomandări:**
1. **Începe cu Easy** pentru a înțelege conceptele de bază
2. **Progresează la Medium** pentru exersare
3. **Folosește Hard** pentru pregătirea finală
4. **Test Mode** pentru simularea examenului
5. **Analizează feedback-ul** pentru a înțelege greșelile

### **Strategii:**
- **Nash**: Încearcă să identifici best response pentru fiecare jucător
- **MinMax**: Urmează algoritmul pas cu pas, notează tăierile
- **CSP**: Aplică optimizarea specificată, verifică constrângerile la fiecare pas

---

## 📄 Licență

Acest proiect este creat pentru scopuri educaționale.

---

## 🤝 Contribuții

Pentru întrebări sau sugestii, deschide un issue sau contactează dezvoltatorii.

---

**SmarTest** - Pregătire inteligentă pentru examene! 🚀
