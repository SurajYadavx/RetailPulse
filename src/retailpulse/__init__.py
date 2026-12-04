"""RetailPulse course project."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
DATA = ROOT / "data/processed"
BI = ROOT / "bi/exports"
REPORT = ROOT / "reports"
FIG = REPORT / "figures"
SEED = 42
CUT = pd.Timestamp("2011-09-01")
END = CUT + pd.Timedelta(days=90)
