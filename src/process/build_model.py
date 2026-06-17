"""
The actual "product" maths: estimate a fair price for a used road bike from
its specs, then score how good a given asking price is.

We keep the model simple and explainable. A random forest on a handful of
features (frame, groupset, brand, age, condition) is enough to beat eyeballing
a listing, and we can tell a buyer roughly why a price looks high or low.
"""

import joblib
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

MODEL_PATH = os.environ.get("BIKEVAL_MODEL", "models/price_model.joblib")

# order matters, the model expects these columns
CAT_COLS = ["brand", "frame", "groupset", "condition"]
NUM_COLS = ["age"]


def build_features(df):
    df = df.copy()
    # fill the model year gaps with the median so a missing year doesn't break us
    if df["model_year"].isna().any():
        med = df["model_year"].median()
        df["model_year"] = df["model_year"].fillna(med)
    df["age"] = 2026 - df["model_year"]
    for c in CAT_COLS:
        df[c] = df[c].fillna("unknown").astype(str)
    return df


def _encode(df, categories=None):
    # plain one hot. we store the category list so train and serve line up.
    if categories is None:
        categories = {c: sorted(df[c].unique().tolist()) for c in CAT_COLS}
    parts = [df[NUM_COLS].reset_index(drop=True)]
    for c in CAT_COLS:
        for val in categories[c]:
            parts.append(pd.Series((df[c] == val).astype(int).values,
                                    name=f"{c}={val}"))
    X = pd.concat(parts, axis=1)
    return X, categories


def train(df):
    df = build_features(df)
    df = df[df["price_twd"] > 0]
    X, categories = _encode(df)
    y = df["price_twd"].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=1)
    model = RandomForestRegressor(n_estimators=200, max_depth=12,
                                  min_samples_leaf=3, random_state=1)
    model.fit(Xtr, ytr)

    pred = model.predict(Xte)
    mae = mean_absolute_error(yte, pred)
    # mean absolute percentage error is easier to read for a price
    mape = np.mean(np.abs((yte - pred) / yte)) * 100
    print(f"trained on {len(Xtr)} rows. test MAE = {mae:,.0f} TWD, "
          f"MAPE = {mape:.1f}%")

    bundle = {"model": model, "categories": categories,
              "feature_cols": X.columns.tolist()}
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)
    return bundle


def load_model():
    return joblib.load(MODEL_PATH)


def predict_df(df, bundle=None):
    if bundle is None:
        bundle = load_model()
    df = build_features(df)
    X, _ = _encode(df, bundle["categories"])
    # make sure columns match what we trained on
    X = X.reindex(columns=bundle["feature_cols"], fill_value=0)
    df = df.copy()
    df["predicted_twd"] = bundle["model"].predict(X)
    df["deal_score"] = (df["predicted_twd"] - df["price_twd"]) / df["predicted_twd"]
    return df


def predict_one(spec, bundle=None):
    """spec is a dict with brand/frame/groupset/condition/model_year/price_twd."""
    row = {**spec}
    row.setdefault("price_twd", 0)
    df = pd.DataFrame([row])
    out = predict_df(df, bundle)
    return {
        "predicted_twd": float(out["predicted_twd"].iloc[0]),
        "deal_score": float(out["deal_score"].iloc[0]),
    }
