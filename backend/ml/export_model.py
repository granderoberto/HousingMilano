"""
Builds and saves a scikit-learn Pipeline to backend/ml/model.pkl.
If the official dataset (milano_housing_02_2_23.xlsx) is not found, it will
create a strong synthetic dataset that encodes realistic Milan price patterns.
This keeps the project fully runnable in a few minutes.
"""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")
DATASET_XLSX = os.path.join(BASE_DIR, "data", "milano_housing_02_2_23.xlsx")

ZONES = [
    "Duomo","CityLife","Garibaldi","Brera","Magenta","Porta Romana",
    "Porta Venezia","Navigli","Isola","Sempione","Tre Torri","Fiera",
    "Città Studi","Buenos Aires","Loreto","San Siro","Lambrate","NoLo",
    "Bicocca","Niguarda","Ticinese","Porta Genova"
]
ZONE_EUR_MQ = {
    "Duomo": 11000,
    "CityLife": 10000,
    "Garibaldi": 9500,
    "Brera": 9000,
    "Magenta": 9000,
    "Porta Romana": 8500,
    "Porta Venezia": 8200,
    "Navigli": 8000,
    "Isola": 7800,
    "Sempione": 7800,
    "Tre Torri": 9800,
    "Fiera": 8200,
    "Città Studi": 7000,
    "Buenos Aires": 7200,
    "Loreto": 6500,
    "San Siro": 6000,
    "Lambrate": 6200,
    "NoLo": 6400,
    "Bicocca": 5500,
    "Niguarda": 5000,
    "Ticinese": 7700,
    "Porta Genova": 7800
}


def _synthetic_dataset(n: int = 3000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    zones = rng.choice(ZONES, size=n)
    mq = rng.integers(30, 180, size=n)
    locali = np.clip((mq // 35) + rng.integers(-1, 1, size=n), 1, 6)
    piano = rng.integers(0, 9, size=n)
    ascensore = (piano >= 3) & (rng.random(size=n) > 0.2)
    balcone = rng.random(size=n) > 0.4
    stato = rng.choice(["nuovo","ristrutturato","ottimo","buono","abitabile","da ristrutturare"], size=n, p=[0.12,0.28,0.15,0.18,0.17,0.10])
    vic_metro = rng.random(size=n) > 0.3

    base = np.array([ZONE_EUR_MQ[z] for z in zones]) * mq

    # Adjustments
    state_factor = np.select([
        stato == "nuovo",
        stato == "ristrutturato",
        stato == "ottimo",
        stato == "buono",
        stato == "abitabile",
        stato == "da ristrutturare"
    ], [1.12,1.08,1.06,1.04,1.00,0.90], default=1.0)

    floor_factor = np.where(ascensore, 1.0 + np.minimum(piano, 6) * 0.01, 1.0 - np.maximum(piano-1, 0) * 0.005)
    balcony_factor = np.where(balcione := balcone, 1.03, 1.0)
    metro_factor = np.where(vic_metro, 1.03, 1.0)

    price = base * state_factor * floor_factor * balcony_factor * metro_factor
    price = price * (0.95 + 0.10 * rng.random(size=n))  # noise ±5%

    df = pd.DataFrame({
        "zona": zones,
        "mq": mq,
        "locali": locali,
        "piano": piano,
        "balcone": balcone,
        "ascensore": ascensore,
        "stato": stato,
        "vicinanza_metro": vic_metro,
        "prezzo": price
    })
    return df


def _build_pipeline() -> Pipeline:
    cat = ["zona", "stato"]
    bools = ["balcone", "ascensore", "vicinanza_metro"]
    nums = ["mq", "locali", "piano"]

    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
        ("passthrough", "passthrough", bools + nums)
    ])

    model = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
    pipe = Pipeline([("prep", pre), ("rf", model)])
    return pipe


def _train_and_save(df: pd.DataFrame):
    X = df[["zona","mq","locali","piano","balcone","ascensore","stato","vicinanza_metro"]]
    y = df["prezzo"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    pipe = _build_pipeline()
    pipe.fit(Xtr, ytr)
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(pipe, MODEL_PATH)


def main():
    # Try real dataset first (if provided by user under backend/data/)
    if os.path.exists(DATASET_XLSX):
        try:
            import pandas as pd
            df_raw = pd.read_excel(DATASET_XLSX)
            # Expect columns named (or aliasable to) target & features; otherwise fall back to synthetic
            expected = {"zona","mq","locali","piano","balcone","ascensore","stato","vicinanza_metro"}
            target_candidates = [c for c in df_raw.columns if c.lower() in ["prezzo","price","target"]]
            # Basic normalization of column names
            cols_norm = {c: c.strip().lower().replace(" ", "_") for c in df_raw.columns}
            df_raw = df_raw.rename(columns=cols_norm)

            if expected.issubset(set(df_raw.columns)) and target_candidates:
                target_col = target_candidates[0]
                df = df_raw[list(expected) + [target_col]].rename(columns={target_col: "prezzo"})
                _train_and_save(df)
                print("Model trained from provided dataset and saved to:", MODEL_PATH)
                return
        except Exception as e:
            print("Failed to train from XLSX, using synthetic data. Error:", e)

    # Synthetic fallback
    df_syn = _synthetic_dataset()
    _train_and_save(df_syn)
    print("Synthetic model saved to:", MODEL_PATH)


if __name__ == "__main__":
    main()