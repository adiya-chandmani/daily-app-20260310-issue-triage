import sys
from pathlib import Path

# Ensure repo root is on sys.path for tests without requiring packaging.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
