from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = Path(__file__).resolve().parent.parent
TAB_DIR = BASE_DIR / "outputs" / "tables"


def compute_metrics(df_sub: pd.DataFrame) -> dict:
    y_true = df_sub["observed"].to_numpy()
    y_pred = df_sub["predicted"].to_numpy()
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))
    mape = float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)
    return {"n": len(y_true), "mae": mae, "rmse": rmse, "r2": r2, "mape_pct": mape}


def run_evaluation():
    preds = pd.read_csv(TAB_DIR / "prediction_results.csv")

    rows = []
    for (task, split, model), grp in preds.groupby(["task", "split", "model"]):
        m = compute_metrics(grp)
        rows.append({"task": task, "split": split, "model": model, **m})

    comp_df = pd.DataFrame(rows).sort_values(["task", "split", "rmse"]).reset_index(drop=True)
    comp_df.to_csv(TAB_DIR / "model_comparison.csv", index=False)

    cv_only = comp_df[comp_df["split"] == "CV_1996_2019"].reset_index(drop=True)
    cv_only.to_csv(TAB_DIR / "model_validation_results.csv", index=False)

    print("Evaluation complete. Summary:")
    print(comp_df.to_string(index=False))
    return comp_df


if __name__ == "__main__":
    run_evaluation()
