Instalare și rulare

Versiuni: 
- Python 3.8+
- Node.js 14+ și npm
- Git (opțional)

Instalare:

1. Instalare dependențe Python: 
pip install -r requirements.txt

Sau dacă se foloseste un virtual environment:
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt


2. Instalare dependențe Frontend

cd frontend
npm install

3. Rulare

=== Backend ===
python run_backend.py

Backend-ul va rula pe http://localhost:5000

=== Frontend ===

Într-un terminal separat:

cd frontend
npm start

Frontend-ul va rula pe http://localhost:3000

