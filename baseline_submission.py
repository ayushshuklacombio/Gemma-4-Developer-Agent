"""
baseline_submission.py
Optimized LightGBM Baseline with Feature Factory, Stratified K-Fold CV, and Optuna Tuning.
Built adhering to the Feature Factory and Optuna Tuning skills.
"""

import os
import re
import json
import warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import accuracy_score, log_loss, f1_score
from sklearn.preprocessing import LabelEncoder
import optuna
from optuna.samplers import TPESampler

warnings.filterwarnings("ignore")
optuna.logging.set_verbosity(optuna.logging.WARNING)

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
CONFIG = {
    "data_jsonl": "tasks.jsonl",
    "train_csv": "train.csv",
    "test_csv": "test.csv",
    "n_splits": 5,
    "seed": 42,
    "optuna_trials": 15,
    "early_stopping_rounds": 50,
    "output_predictions": "baseline_predictions.csv",
}

# -----------------------------------------------------------------------------
# 1. Feature Factory
# -----------------------------------------------------------------------------
class FeatureFactory:
    """
    Modular, leak-free feature engineering factory for tabular & unstructured data.
    """
    def __init__(self):
        self.label_encoders = {}
        self.cat_cols = []
        self.num_cols = []

    def extract_from_tasks(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extracts engineered numerical and categorical features from tasks metadata."""
        features = pd.DataFrame(index=df.index)

        # Instance / text length features
        if "problem_statement" in df.columns:
            features["prob_char_len"] = df["problem_statement"].fillna("").apply(len)
            features["prob_word_count"] = df["problem_statement"].fillna("").apply(lambda s: len(s.split()))
            features["prob_line_count"] = df["problem_statement"].fillna("").apply(lambda s: s.count("\n"))
            features["prob_code_blocks"] = df["problem_statement"].fillna("").apply(lambda s: s.count("```"))
            features["prob_exceptions"] = df["problem_statement"].fillna("").apply(
                lambda s: len(re.findall(r"\b[A-Z][a-zA-Z0-9]*(?:Error|Exception)\b", s))
            )
            features["prob_py_files"] = df["problem_statement"].fillna("").apply(
                lambda s: len(re.findall(r"[a-zA-Z0-9_\-\./]+\.py\b", s))
            )

        # Hints text features
        if "hints_text" in df.columns:
            features["hints_len"] = df["hints_text"].fillna("").apply(len)
            features["has_hints"] = (features["hints_len"] > 0).astype(int)

        # Patch stats features (when available in tasks)
        if "patch" in df.columns:
            features["patch_char_len"] = df["patch"].fillna("").apply(len)
            features["patch_lines_added"] = df["patch"].fillna("").apply(
                lambda s: sum(1 for line in s.splitlines() if line.startswith("+") and not line.startswith("+++"))
            )
            features["patch_lines_removed"] = df["patch"].fillna("").apply(
                lambda s: sum(1 for line in s.splitlines() if line.startswith("-") and not line.startswith("---"))
            )
            features["patch_net_lines"] = features["patch_lines_added"] - features["patch_lines_removed"]

        # Temporal / created_at features
        if "created_at" in df.columns:
            dates = pd.to_datetime(df["created_at"], errors="coerce")
            features["created_year"] = dates.dt.year.fillna(2026).astype(int)
            features["created_month"] = dates.dt.month.fillna(1).astype(int)
            features["created_day"] = dates.dt.day.fillna(1).astype(int)
            features["created_dayofweek"] = dates.dt.dayofweek.fillna(0).astype(int)
            features["created_is_weekend"] = (features["created_dayofweek"] >= 5).astype(int)

        # Statistical aggregations across numerical features
        num_cols = features.select_dtypes(include=[np.number]).columns.tolist()
        if len(num_cols) >= 2:
            features["stat_mean"] = features[num_cols].mean(axis=1)
            features["stat_std"] = features[num_cols].std(axis=1).fillna(0)
            features["stat_max"] = features[num_cols].max(axis=1)

        return features

    def fit_transform_tabular(self, df: pd.DataFrame, drop_cols=None) -> pd.DataFrame:
        """General tabular feature extraction and frequency encoding."""
        df = df.copy()
        drop_cols = drop_cols or []
        cols = [c for c in df.columns if c not in drop_cols]
        
        self.cat_cols = df[cols].select_dtypes(include=["object", "category"]).columns.tolist()
        self.num_cols = df[cols].select_dtypes(include=[np.number]).columns.tolist()

        for col in self.cat_cols:
            freq = df[col].value_counts(normalize=True)
            df[f"{col}_freq"] = df[col].map(freq).fillna(0)
            df[col] = df[col].astype("category")

        if len(self.num_cols) >= 2:
            df["num_mean"] = df[self.num_cols].mean(axis=1)
            df["num_std"] = df[self.num_cols].std(axis=1).fillna(0)

        return df

# -----------------------------------------------------------------------------
# 2. Optuna Hyperparameter Tuning
# -----------------------------------------------------------------------------
def optimize_hyperparameters(X: pd.DataFrame, y: np.ndarray, num_classes: int, is_multiclass: bool):
    """Bayesian hyperparameter optimization using Optuna TPESampler."""
    print(f"\n[Optuna] Starting hyperparameter search ({CONFIG['optuna_trials']} trials)...")

    def objective(trial):
        params = {
            "verbosity": -1,
            "random_state": CONFIG["seed"],
            "learning_rate": trial.suggest_float("learning_rate", 0.02, 0.2, log=True),
            "num_leaves": trial.suggest_int("num_leaves", 15, 127),
            "max_depth": trial.suggest_int("max_depth", 3, 10),
            "min_child_samples": trial.suggest_int("min_child_samples", 5, 50),
            "subsample": trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
            "reg_alpha": trial.suggest_float("reg_alpha", 1e-6, 5.0, log=True),
            "reg_lambda": trial.suggest_float("reg_lambda", 1e-6, 5.0, log=True),
            "n_estimators": 500,
        }

        if is_multiclass:
            params["objective"] = "multiclass"
            params["num_class"] = num_classes
        else:
            params["objective"] = "binary"

        # 3-Fold Stratified CV for fast tuning evaluation
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=CONFIG["seed"])
        scores = []

        for tr_idx, val_idx in cv.split(X, y):
            X_tr, y_tr = X.iloc[tr_idx], y[tr_idx]
            X_va, y_va = X.iloc[val_idx], y[val_idx]

            model = lgb.LGBMClassifier(**params)
            model.fit(
                X_tr, y_tr,
                eval_set=[(X_va, y_va)],
                callbacks=[lgb.early_stopping(stopping_rounds=25, verbose=False)],
            )

            preds = model.predict(X_va)
            scores.append(accuracy_score(y_va, preds))

        return np.mean(scores)

    study = optuna.create_study(direction="maximize", sampler=TPESampler(seed=CONFIG["seed"]))
    study.optimize(objective, n_trials=CONFIG["optuna_trials"])

    print(f"[Optuna] Best trial score (Validation Accuracy): {study.best_value:.4f}")
    print(f"[Optuna] Best parameters: {study.best_params}")
    return study.best_params

# -----------------------------------------------------------------------------
# 3. Main Training & Validation Loop
# -----------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("LightGBM Stratified K-Fold Baseline Pipeline")
    print("=" * 60)

    # 1. Load Data
    if os.path.exists(CONFIG["train_csv"]):
        print(f"[Data] Loading tabular CSV: {CONFIG['train_csv']}")
        raw_df = pd.read_csv(CONFIG["train_csv"])
        target_col = "target" if "target" in raw_df.columns else raw_df.columns[-1]
        factory = FeatureFactory()
        X = factory.fit_transform_tabular(raw_df, drop_cols=[target_col])
        y_raw = raw_df[target_col]
        le = LabelEncoder()
        y = le.fit_transform(y_raw)
    elif os.path.exists(CONFIG["data_jsonl"]):
        print(f"[Data] Loading benchmark dataset: {CONFIG['data_jsonl']}")
        raw_df = pd.read_json(CONFIG["data_jsonl"], lines=True)
        print(f"[Data] Total records loaded: {len(raw_df)}")

        target_col = "repo"
        print(f"[Data] Target column for classification: '{target_col}'")
        
        # Filter rare classes (< 2 instances) for stratified splitting
        counts = raw_df[target_col].value_counts()
        valid_classes = counts[counts >= 2].index
        raw_df = raw_df[raw_df[target_col].isin(valid_classes)].reset_index(drop=True)
        print(f"[Data] Filtered records with sufficient samples per class: {len(raw_df)}")

        factory = FeatureFactory()
        X = factory.extract_from_tasks(raw_df)
        le = LabelEncoder()
        y = le.fit_transform(raw_df[target_col])
    else:
        raise FileNotFoundError("No valid data files found in workspace.")

    num_classes = len(np.unique(y))
    is_multiclass = num_classes > 2
    print(f"[Data] Features matrix: {X.shape} | Classes: {num_classes} ({list(le.classes_)})")

    # 2. Hyperparameter Optimization via Optuna
    best_params = optimize_hyperparameters(X, y, num_classes, is_multiclass)
    
    # 3. Stratified K-Fold Training
    print(f"\n[Training] Executing {CONFIG['n_splits']}-Fold Stratified Cross-Validation...")
    skf = StratifiedKFold(n_splits=CONFIG["n_splits"], shuffle=True, random_state=CONFIG["seed"])
    
    oof_preds = np.zeros(len(X), dtype=int)
    oof_probs = np.zeros((len(X), num_classes))
    fold_scores = []

    model_params = {
        **best_params,
        "n_estimators": 1000,
        "random_state": CONFIG["seed"],
        "verbosity": -1,
        "objective": "multiclass" if is_multiclass else "binary",
    }
    if is_multiclass:
        model_params["num_class"] = num_classes

    models = []
    for fold, (train_idx, val_idx) in enumerate(skf.split(X, y)):
        X_train, y_train = X.iloc[train_idx], y[train_idx]
        X_val, y_val = X.iloc[val_idx], y[val_idx]

        model = lgb.LGBMClassifier(**model_params)
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(stopping_rounds=CONFIG["early_stopping_rounds"], verbose=False)],
        )

        val_probs = model.predict_proba(X_val)
        val_preds = np.argmax(val_probs, axis=1) if is_multiclass else (val_probs[:, 1] > 0.5).astype(int)
        
        oof_probs[val_idx] = val_probs
        oof_preds[val_idx] = val_preds
        models.append(model)

        acc = accuracy_score(y_val, val_preds)
        f1 = f1_score(y_val, val_preds, average="weighted")
        fold_scores.append(acc)
        print(f"  -> Fold {fold + 1}/{CONFIG['n_splits']} | Accuracy: {acc:.4f} | Weighted F1: {f1:.4f}")

    # Overall OOF Evaluation
    overall_acc = accuracy_score(y, oof_preds)
    overall_f1 = f1_score(y, oof_preds, average="weighted")
    print("\n" + "=" * 60)
    print(f"[Results] Mean Fold Accuracy: {np.mean(fold_scores):.4f} +/- {np.std(fold_scores):.4f}")
    print(f"[Results] Overall Out-Of-Fold Accuracy: {overall_acc:.4f}")
    print(f"[Results] Overall Out-Of-Fold Weighted F1: {overall_f1:.4f}")
    print("=" * 60)

    # 4. Generate Predictions DataFrame
    pred_df = pd.DataFrame({
        "instance_id": raw_df["instance_id"] if "instance_id" in raw_df.columns else np.arange(len(raw_df)),
        "true_label": le.inverse_transform(y),
        "predicted_label": le.inverse_transform(oof_preds),
    })
    for i, c_name in enumerate(le.classes_):
        pred_df[f"prob_{c_name}"] = oof_probs[:, i]

    pred_df.to_csv(CONFIG["output_predictions"], index=False)
    print(f"[Output] Predictions saved successfully to: {CONFIG['output_predictions']}")
    print("[Pipeline Status] SUCCESS: Baseline pipeline ran and validated completely.")

if __name__ == "__main__":
    main()

