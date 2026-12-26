# part_c_stats.py
import os
import sqlite3
import pandas as pd
import json
import scipy.stats as stats

DB_PATH = os.path.join("data", "care.db")
agents_file_path = os.path.join("data", "agents.csv")
tickets_file_path = os.path.join("data/clean", "tickets.csv")

def calculate_statistics():
    print("Calculating statistical analytics...")
    if not os.path.exists(agents_file_path):
        print("Agents file is missing.")
        return

    if not os.path.exists(tickets_file_path):
        print("Tickets file is missing.")
        return
        
    df_agents = pd.read_csv(agents_file_path)
    df_tickets = pd.read_csv(tickets_file_path)
    n = 0
    mean = 0
    median = 0
    std_sample = 0.0
    std_population = 0.0
    skew = 0.0
    q1 = 0.0
    q3 = 0.0
    
    # For resolution_hours calculate n, mean, median, std_sample, std_population, skew, q1 and q3.
    n = len(df_tickets["resolution_hours"])
    mean = df_tickets["resolution_hours"].mean()
    median = df_tickets["resolution_hours"].median()
    std_sample = df_tickets["resolution_hours"].std(ddof=1)
    std_population = df_tickets["resolution_hours"].std(ddof=0)
    skew = df_tickets["resolution_hours"].skew()
    q1 = df_tickets["resolution_hours"].quantile(0.25)
    q3 = df_tickets["resolution_hours"].quantile(0.75)

    # Descriptive Statistics
    descriptive = {
        "n": n,
        "mean": mean,
        "median": median,
        "std_sample": std_sample,
        "std_population": std_population,
        "skew": skew,
        "q1": q1,
        "q3": q3
    }

    output_file_path = os.path.join("outputs", "descriptives.csv")

    with open(output_file_path, "w", encoding="utf-8") as f:
        json.dump(descriptive, f, indent=4)
    print("Successfully computed tickets-resolution_hours descriptives statistics.")

    # Outliers calculation.
    IQR = q3 - q1
    multipliers = [1.0, 1.5, 3.0]
    upper_fence_for_multiplier_one = q3 + multipliers[0] * IQR 
    upper_fence_for_multiplier_one_and_half = q3 + multipliers[1] * IQR
    upper_fence_for_multiplier_three = q3 + multipliers[2] * IQR

    lower_fence_for_multiplier_one = q1 - multipliers[0] * IQR 
    lower_fence_for_multiplier_one_and_half = q1 - multipliers[1] * IQR
    lower_fence_for_multiplier_three = q1 - multipliers[2] * IQR

    outlier_cnt_above_upper_fence_with_multiplier_one = (df_tickets["resolution_hours"] > upper_fence_for_multiplier_one).sum()
    outlier_cnt_above_upper_fence_with_multiplier_one_and_half = (df_tickets["resolution_hours"] > upper_fence_for_multiplier_one_and_half).sum()
    outlier_cnt_above_upper_fence_with_multiplier_three = (df_tickets["resolution_hours"] > upper_fence_for_multiplier_three).sum()

    outliers = {
        "outliers count above upper fence with multiplier one": str(outlier_cnt_above_upper_fence_with_multiplier_one),
        "outlier count_above upper fence with multiplier one_and_half": str(outlier_cnt_above_upper_fence_with_multiplier_one_and_half),
        "outlier count above upper fence with multiplier three": str(outlier_cnt_above_upper_fence_with_multiplier_three)
    }

    output_file_path = os.path.join("outputs", "outliers.csv")

    with open(output_file_path, "w", encoding="utf-8") as f:
        json.dump(outliers, f, indent=4)
    print("Successfully computed tickets-resolution_hours outliers statistics.")

    # Sample and see central limit theorem (CLT).
    df_tickets_closed = df_tickets[df_tickets["resolution_hours"] > 0.0]
    srs = df_tickets_closed.sample(400, random_state=7)
    stratified = df_tickets_closed.groupby("city", group_keys=False).sample(frac=400/len(df_tickets_closed), random_state=7)
    convenience = df_tickets_closed.sort_values(by=["city", "ticket_id"]).head(400)

    dict_sample = {"method": "", "n": "", "mean_error": "", "city_tvd": ""}
    lst_sample_metrics = []

    # sampling method: SRS - Simple Random Sampling.
    sample_mean_df_tickets_closed = srs["resolution_hours"].mean()
    population_mean_df_tickets_closed = df_tickets_closed["resolution_hours"].mean()
    srs_sample_mean_error = abs(sample_mean_df_tickets_closed - population_mean_df_tickets_closed)
    sample_city_shares = srs.groupby('city')['resolution_hours'].var()
    population_city_shares = df_tickets_closed.groupby('city')['resolution_hours'].var()
    srs_city_tvd = 0.5 * abs(sample_city_shares - population_city_shares).sum()

    dict_sample["method"] = "srs"
    dict_sample["n"] = str(len(srs))
    dict_sample["mean_error"] = str(srs_sample_mean_error)
    dict_sample["city_tvd"] = str(srs_city_tvd)
    lst_sample_metrics.append(dict_sample.copy())
    dict_sample.clear()

    # sampling method - stratified sampling
    sample_mean_df_tickets_closed = stratified["resolution_hours"].mean()
    population_mean_df_tickets_closed = df_tickets_closed["resolution_hours"].mean()
    stratified_sample_mean_error = abs(sample_mean_df_tickets_closed - population_mean_df_tickets_closed)
    sample_city_shares = stratified.groupby('city')['resolution_hours'].var()
    population_city_shares = df_tickets_closed.groupby('city')['resolution_hours'].var()
    stratified_city_tvd = 0.5 * abs(sample_city_shares - population_city_shares).sum()

    dict_sample["method"] = "stratified"
    dict_sample["n"] = str(len(stratified))
    dict_sample["mean_error"] = str(stratified_sample_mean_error)
    dict_sample["city_tvd"] = str(stratified_city_tvd)
    lst_sample_metrics.append(dict_sample.copy())
    dict_sample.clear()

    # sampling method - convenience sampling
    sample_mean_df_tickets_closed = convenience["resolution_hours"].mean()
    population_mean_df_tickets_closed = df_tickets_closed["resolution_hours"].mean()
    convenience_sample_mean_error = abs(sample_mean_df_tickets_closed - population_mean_df_tickets_closed)
    sample_city_shares = convenience.groupby('city')['resolution_hours'].var()
    population_city_shares = df_tickets_closed.groupby('city')['resolution_hours'].var()
    convenience_city_tvd = 0.5 * abs(sample_city_shares - population_city_shares).sum()

    dict_sample["method"] = "convenience"
    dict_sample["n"] = str(len(convenience))
    dict_sample["mean_error"] = str(convenience_sample_mean_error)
    dict_sample["city_tvd"] = str(convenience_city_tvd)
    lst_sample_metrics.append(dict_sample.copy())
    dict_sample.clear()

    output_file_path = os.path.join("outputs", "sampling.csv")

    with open(output_file_path, "w", encoding="utf-8") as f:
        json.dump(lst_sample_metrics, f, indent=4)
    print("Successfully computed tickets-resolution_hours sampling statistics.")

    # subscribers features building.
    cte_sql = """WITH ticket_agg AS (
    SELECT 
        subscriber_id,
        COUNT(ticket_id) AS tickets_90d,
        ROUND(AVG(CASE WHEN resolution_hours > 0 THEN resolution_hours END), 2) AS avg_resolution_hours,
        COUNT(CASE WHEN LOWER(priority) = 'high' THEN ticket_id ELSE NULL END) AS high_priority_tickets
    FROM tickets
    GROUP BY subscriber_id
),
usage_windows AS (
    SELECT 
        subscriber_id,
        month,
        data_gb,
        AVG(data_gb) OVER (PARTITION BY subscriber_id) AS avg_data_gb,
        (data_gb - LAG(data_gb) OVER (PARTITION BY subscriber_id ORDER BY month)) * 100.0 
            / NULLIF(LAG(data_gb) OVER (PARTITION BY subscriber_id ORDER BY month), 0) AS usage_change_pct,
        AVG(data_gb) OVER (
            PARTITION BY subscriber_id 
            ORDER BY month 
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS usage_3m_avg_gb,
        ROW_NUMBER() OVER (PARTITION BY subscriber_id ORDER BY month DESC) AS rn
    FROM monthly_usage
),
usage_agg AS (
    SELECT 
        subscriber_id,
        ROUND(avg_data_gb, 2) AS avg_data_gb,
        ROUND(usage_change_pct, 2) AS usage_change_pct,
        ROUND(usage_3m_avg_gb, 2) AS usage_3m_avg_gb
    FROM usage_windows
    WHERE rn = 1
),
subscribers_plans_tickets AS (
    SELECT 
        s.subscriber_id, 
        p.line, 
        s.contract, 
        s.tenure_months, 
        s.monthly_charges_inr, 
        s.support_calls_30d, 
        (CASE WHEN s.autopay = 'Yes' THEN 1 ELSE 0 END) AS autopay, 
        COALESCE(t.tickets_90d, 0) AS tickets_90d, 
        COALESCE(t.avg_resolution_hours, 0) AS avg_resolution_hours,
        COALESCE(t.high_priority_tickets, 0) AS high_priority_tickets,
        COALESCE(u.avg_data_gb, 0) AS avg_data_gb,
        COALESCE(u.usage_change_pct, 0) AS usage_change_pct,
        COALESCE(u.usage_3m_avg_gb, 0) AS usage_3m_avg_gb,
        s.cancellation_reason, 
        s.retention_offer_declined, 
        s.churned 
    FROM subscribers s 
    INNER JOIN plans p ON s.plan_id = p.plan_id 
    LEFT JOIN ticket_agg t ON s.subscriber_id = t.subscriber_id
    LEFT JOIN usage_agg u ON s.subscriber_id = u.subscriber_id
)
SELECT * FROM subscribers_plans_tickets;"""

    os.makedirs("outputs", exist_ok=True)
    db_conn = sqlite3.connect(DB_PATH)
    df_subscribers_features = pd.read_sql_query(cte_sql, db_conn)
    df_subscribers_features.to_csv("outputs/subscriber_features.csv", index=False)
    db_conn.close()
    print("Successfully loaded subscriber features into outputs/subscriber_features.csv file")

if __name__ == '__main__':
    calculate_statistics()
