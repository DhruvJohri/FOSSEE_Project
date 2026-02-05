from collections import Counter

import pandas as pd


REQUIRED_COLUMNS = {
    "name": ["equipment name", "name", "equipment"],
    "equipment_type": ["type", "equipment type", "category"],
    "flowrate": ["flowrate", "flow rate", "flow"],
    "pressure": ["pressure"],
    "temperature": ["temperature", "temp"],
}


def _normalize_header(value: str) -> str:
    return value.strip().lower().replace("_", " ")


def map_columns(columns):
    normalized = {_normalize_header(col): col for col in columns}
    mapped = {}
    for target, candidates in REQUIRED_COLUMNS.items():
        for candidate in candidates:
            if candidate in normalized:
                mapped[target] = normalized[candidate]
                break
    return mapped


def load_equipment_dataframe(file_obj):
    df = pd.read_csv(file_obj)
    mapped = map_columns(df.columns)
    missing = [key for key in REQUIRED_COLUMNS if key not in mapped]
    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing)
            + ". Expected columns like Equipment Name, Type, Flowrate, Pressure, Temperature."
        )

    df = df.rename(
        columns={
            mapped["name"]: "name",
            mapped["equipment_type"]: "equipment_type",
            mapped["flowrate"]: "flowrate",
            mapped["pressure"]: "pressure",
            mapped["temperature"]: "temperature",
        }
    )

    df["name"] = df["name"].astype(str).str.strip()
    df["equipment_type"] = df["equipment_type"].astype(str).str.strip()
    for col in ["flowrate", "pressure", "temperature"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["name", "equipment_type"], how="any")
    return df


def build_summary(df):
    count = int(len(df))
    averages = {
        "flowrate": float(df["flowrate"].mean()) if count else 0.0,
        "pressure": float(df["pressure"].mean()) if count else 0.0,
        "temperature": float(df["temperature"].mean()) if count else 0.0,
    }
    type_counts = Counter(df["equipment_type"].fillna("Unknown"))
    distribution = dict(sorted(type_counts.items(), key=lambda x: x[0].lower()))
    return {
        "total_count": count,
        "averages": averages,
        "type_distribution": distribution,
    }
