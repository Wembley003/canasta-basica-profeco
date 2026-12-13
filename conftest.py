"""Hace importables los paquetes del proyecto (src, access) en pytest.

Sin esto, `from access.dump_from_gold import ...` solo funciona si
pytest se corre como `python -m pytest` desde la raíz; con
`pytest` a secas, sys.path no trae la raíz y los imports fallan.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
