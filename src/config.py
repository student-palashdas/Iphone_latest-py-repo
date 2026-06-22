from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "iphone_lifecycle_synthetic.csv"

APP_TITLE = "iPhone Model Product Life Cycle Study"

LIFECYCLE_ORDER = ["Introduction", "Growth", "Maturity", "Decline"]
DIFFUSION_ORDER = [
    "Innovators",
    "Early Adopters",
    "Early Majority",
    "Late Majority",
    "Laggards",
]

COLORWAY = [
    "#2dd4bf",
    "#60a5fa",
    "#f59e0b",
    "#f472b6",
    "#a78bfa",
    "#34d399",
    "#fb7185",
]

STAGE_COLORS = {
    "Introduction": "#38bdf8",
    "Growth": "#22c55e",
    "Maturity": "#f59e0b",
    "Decline": "#ef4444",
}

DIFFUSION_COLORS = {
    "Innovators": "#67e8f9",
    "Early Adopters": "#2dd4bf",
    "Early Majority": "#84cc16",
    "Late Majority": "#f59e0b",
    "Laggards": "#fb7185",
}
