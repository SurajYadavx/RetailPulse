"""Allow python -m retailpulse.run_all from the project root."""
from pathlib import Path
__path__.append(str(Path(__file__).resolve().parents[1] / "src/retailpulse"))
from src.retailpulse import BI, CUT, DATA, END, FIG, RAW, REPORT, ROOT, SEED
