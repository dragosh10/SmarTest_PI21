"""
Entry point pentru aplicația Flask.
Suprimă avertismentele NumPy MINGW-W64 înainte de import.
"""
import warnings
import os
import sys

# Suprimă avertismentele NumPy MINGW-W64 pe Windows
# Trebuie setat înainte de orice import care folosește NumPy
warnings.filterwarnings('ignore', category=RuntimeWarning)
warnings.filterwarnings('ignore', message='.*MINGW-W64.*')
warnings.filterwarnings('ignore', message='.*CRASHES ARE TO BE EXPECTED.*')
warnings.filterwarnings('ignore', message='.*invalid value encountered.*')
warnings.filterwarnings('ignore', module='numpy.core.getlimits')

# Suprimă și warning-urile de import
if not sys.warnoptions:
    warnings.simplefilter("ignore")

# Acum putem importa aplicația
from .app import create_app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)

