#!/usr/bin/env python
"""Script simplu pentru a rula backend-ul Flask."""
import sys
import os
import traceback

# Adaugă directorul rădăcină la path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Importing Flask app...")
    from src.api.app import create_app
    print("Creating app...")
    app = create_app()
    print("Starting Flask backend on http://0.0.0.0:5000")
    print("Press CTRL+C to stop")
    app.run(debug=True, host='0.0.0.0', port=5000)
except Exception as e:
    print(f"ERROR: {e}")
    traceback.print_exc()
    sys.exit(1)

