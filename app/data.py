import pandas as pd
from typing import Any

# Global variabel for att lagra det uppladdade datasetet
_dataset: pd.DataFrame | None = None

def store_dataset(df: pd.DataFrame) -> None:
    global _dataset
    _dataset = df

def get_dataset() -> pd.DataFrame | None:
    return _dataset

def get_stats() -> dict[str, Any]:
    if _dataset is None:
        return {}
    return _dataset.describe(include="all").fillna("").to_dict()
