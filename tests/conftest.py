import os
import sys

# Permite ejecutar `pytest` desde cualquier carpeta del proyecto.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
