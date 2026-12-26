import os
import sqlite3
import pandas as pd
import numpy as np
import json
import csv
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
from sklearn.pipeline import Pipeline

FILE_PATH = os.path.join("outputs", "subscriber_features.csv")
Will_Churn = ["No", "Yes"]

def run_model_pipeline():
    print("Starting churn modeling machine learning pipeline...")
    
    df_subscribers_features = pd.read_csv(FILE_PATH)

    # x - represents Independent variables, y represents the dependent variable.
    X = df_subscribers_features[["line", "contract", "tenure_months", "monthly_charges_inr", "support_calls_30d", "autopay", "tickets_90d", "avg_resolution_hours", "high_priority_tickets", "usage_change_pct", "usage_3m_avg_gb"]]
    y = df_subscribers_features["churned"]

    numeric_features = ["tenure_months", "monthly_charges_inr", "support_calls_30d", "autopay", "tickets_90d", "avg_resolution_hours", "high_priority_tickets", "usage_change_pct", "usage_3m_avg_gb"]
    categorical_features = ["line", "contract"]

    # Train Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ]
    )

    pipeline = Pipeline(
        [
            ("preprocessor", preprocessor),
            ("model", LogisticRegression()),
        ]
    )

    # Stratified K-Fold validation
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = []
    for train_idx, val_idx in skf.split(X_train, y_train):
        X_tr, y_tr = X_train.iloc[train_idx], y_train.iloc[train_idx]
        X_val, y_val = X_train.iloc[val_idx], y_train.iloc[val_idx]
        pipeline.fit(X_tr, y_tr)
        val_probs = pipeline.predict_proba(X_val)[:, 1]
        cv_scores.append(roc_auc_score(y_val, val_probs))

    pipeline.fit(X_train, y_train)
    
    train_preds = pipeline.predict(X_train)
    train_probs = pipeline.predict_proba(X_train)[:, 1]
    
    test_preds = pipeline.predict(X_test)
    test_probs = pipeline.predict_proba(X_test)[:, 1]
    test_auc = roc_auc_score(y_test, test_probs)

    # Write the output of the trained LogisticRegression model to "churn_report.csv".
    churn_report = []
    churners_count_test = 0
    
    test_subscriber_ids = df_subscribers_features.loc[X_test.index, "subscriber_id"].values

    for i in range(len(test_preds)):
        pred_label = Will_Churn[test_preds[i]]
        if pred_label == "Yes":
            churners_count_test += 1

        prob = test_probs[i]
        perc = f"{round((prob * 100), 2)}%"
        churn_report.append([test_subscriber_ids[i], pred_label, prob, perc])

    REPORT_FILE_PATH = os.path.join("outputs", "churn_report.csv")
    os.makedirs(os.path.dirname(REPORT_FILE_PATH), exist_ok=True)
    with open(REPORT_FILE_PATH, "w", encoding="utf-8", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["subscriber_id", "churn", "churn_probability", "churn_percentage"])
        writer.writerows(churn_report)

    # Write Train Rows, Test Rows, Train Churners and Test Churners, lazy accuracy and lazy recall to split and baseline
    churners_count_train = 0
    churn_report_train = []
    
    train_subscriber_ids = df_subscribers_features.loc[X_train.index, "subscriber_id"].values
    for i in range(len(train_preds)):
        pred_label_train = Will_Churn[train_preds[i]]
        if pred_label_train == "Yes":
            churners_count_train += 1

        prob_train = train_probs[i]
        perc_train = f"{round((prob_train * 100), 2)}%"
        churn_report_train.append([train_subscriber_ids[i], pred_label_train, prob_train, perc_train])

    true_negative, false_postive, false_negative, true_positive = confusion_matrix(y_test, test_preds).ravel()
    lazy_accuracy = (true_positive + true_negative) / (true_positive + true_negative + false_postive + false_negative)
    lazy_recall = true_positive / (true_positive + false_negative) if (true_positive + false_negative) > 0 else 0.0
    train_rows_count = len(X_train)
    test_rows_count = len(X_test)
    train_churners_count = churners_count_train
    test_churners_count = churners_count_test

    split_baseline = {
        "train_rows_count": str(train_rows_count),
        "test_rows_count": str(test_rows_count),
        "train_churners_count": str(train_churners_count),
        "test_churners_count": str(test_churners_count),
        "lazy_accuracy": str(lazy_accuracy),
        "lazy_recall": str(lazy_recall)
    }

    with open("outputs/split_and_baseline.json", "w", encoding="utf-8") as file:
        json.dump(split_baseline, file, indent=4)

    #Write churn report of train recs to churn_report_train.csv; churn report of test recs already in churn_report.csv
    
    REP_FILE_PATH = os.path.join("outputs", "churn_report_train.csv")
    os.makedirs(os.path.dirname(REP_FILE_PATH), exist_ok=True)
    with open(REP_FILE_PATH, "w", encoding="utf-8", newline='') as of:
        writer = csv.writer(of)
        writer.writerow(["subscriber_id", "churn", "churn_probability", "churn_percentage"])
        writer.writerows(churn_report_train)

    # Cost-Benefit Matrix calculations
    best_threshold = 0.5
    min_cost = float("inf")
    for t in np.linspace(0.1, 0.9, 9):
        temp_preds = (test_probs >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_test, temp_preds).ravel()
        total_cost = (fn * 150) + (tp * 35) + (fp * 20)
        if total_cost < min_cost:
            min_cost = total_cost
            best_threshold = t

    baseline_cost = y_test.sum() * 150
    savings = baseline_cost - min_cost

    metrics_report = {
        "cross_validation_mean_auc": float(np.mean(cv_scores)),
        "test_holdout_auc_roc": float(test_auc),
        "baseline_churn_cost_inr": float(baseline_cost),
        "optimized_churn_cost_inr": float(min_cost),
        "net_financial_saving_inr": float(savings),
        "optimal_decision_threshold": float(best_threshold)
    }

    with open("outputs/model_metrics_report.json", "w", encoding="utf-8") as f:
        json.dump(metrics_report, f, indent=4)
    print("Churn model pipeline executed successfully.")

if __name__ == '__main__':
    run_model_pipeline()