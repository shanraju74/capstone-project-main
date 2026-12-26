import pandas as pd
import os
import sqlite3
import json
import csv
from contextlib import closing

def ingest_data():
    # Define file paths
    usage_path = 'data/monthly_usage.csv'
    plans_path = 'data/plans.csv'
    subs_path = 'data/raw_subscribers.csv'
    agents_path = 'data/agents.csv'
    tickets_path = 'data/ticket_store.json'
    tot_tbl_recs_before_dup_removal = {"subs_cnt":0,"plans_cnt":0,"mon_usage_cnt":0,"agents_cnt":0,"tkts_cnt":0}
    tot_tbl_recs_after_dup_removal = {"subs_cnt":0,"plans_cnt":0,"mon_usage_cnt":0,"agents_cnt":0,"tkts_cnt":0}
    fmt_msg1 = ""
    fmt_msg2 = ""
    tot_missing_vals_subs = 0
    tot_invalid_vals_subs = 0
    tot_missing_vals_tkts = 0
    tot_invalid_vals_tkts = 0
    lst_aud_rep_stats = [] #Empty list.
    dict_aud_rep_stats = {"File_Name": "","Actual_Rows_Count": 0,"Duplicate_Rows_Count": 0}

    print("Ingesting datasets...")
    
    # Load datasets
    df_usage = pd.read_csv(usage_path)
    df_plans = pd.read_csv(plans_path)
    df_subs = pd.read_csv(subs_path)
    df_agents = pd.read_csv(agents_path)
    df_tickets = pd.read_json(tickets_path)

    tot_tbl_recs_before_dup_removal["subs_cnt"] = len(df_subs)
    tot_tbl_recs_before_dup_removal["plans_cnt"] = len(df_plans)
    tot_tbl_recs_before_dup_removal["mon_usage_cnt"] = len(df_usage)
    tot_tbl_recs_before_dup_removal["agents_cnt"] = len(df_agents)
    tot_tbl_recs_before_dup_removal["tkts_cnt"] = len(df_tickets)
    
    #Drop the duplicates from all table records.
    df_subs = df_subs.drop_duplicates(keep='first')
    df_subs = df_subs.sort_values(by='last_updated', ascending=True)
    df_subs = df_subs.drop_duplicates(subset=["subscriber_id"], keep='last')  # retain latest record
    tot_missing_vals_subs = tot_missing_vals_subs + df_subs['tenure_months'].isna().sum()
    df_subs['tenure_months'] = df_subs['tenure_months'].fillna(0)
    tot_invalid_vals_subs = tot_invalid_vals_subs + (df_subs['tenure_months'] < 0).sum()
    df_subs['tenure_months'] = df_subs['tenure_months'].clip(lower=0)
    tot_missing_vals_subs = tot_missing_vals_subs + df_subs['monthly_charges_inr'].isna().sum()
    df_subs['monthly_charges_inr'] = df_subs['monthly_charges_inr'].fillna(0)
    tot_invalid_vals_subs = tot_invalid_vals_subs + (df_subs['monthly_charges_inr'] < 0).sum()
    df_subs['monthly_charges_inr'] = df_subs['monthly_charges_inr'].clip(lower=0)
    tot_missing_vals_subs = tot_missing_vals_subs + df_subs['plan_id'].isna().sum()
    df_subs['plan_id'] = df_subs['plan_id'].fillna('0')
    tot_missing_vals_tkts = tot_missing_vals_tkts + df_tickets['resolution_hours'].isna().sum()
    df_tickets['resolution_hours'] = df_tickets['resolution_hours'].fillna(0)
    tot_invalid_vals_tkts = tot_invalid_vals_tkts + (df_tickets['resolution_hours'] < 0).sum()
    df_tickets['resolution_hours'] = df_tickets['resolution_hours'].clip(lower=0)
    df_plans = df_plans.drop_duplicates(keep='first')
    df_usage = df_usage.drop_duplicates(keep='first')
    df_agents = df_agents.drop_duplicates(keep='first')
    df_tickets = df_tickets.drop_duplicates(keep='first')
    df_subs_with_invalid_planid = df_subs[~df_subs['plan_id'].isin(df_plans['plan_id'])]
    df_subs = df_subs[df_subs['plan_id'].isin(df_plans['plan_id'])] # Drop subscribers with invalid plan id.

    tot_tbl_recs_after_dup_removal["subs_cnt"] = len(df_subs)
    tot_tbl_recs_after_dup_removal["plans_cnt"] = len(df_plans)
    tot_tbl_recs_after_dup_removal["mon_usage_cnt"] = len(df_usage)
    tot_tbl_recs_after_dup_removal["agents_cnt"] = len(df_agents)
    tot_tbl_recs_after_dup_removal["tkts_cnt"] = len(df_tickets)

    dict_aud_rep_stats["File_Name"] = "raw_subscribers.csv"
    dict_aud_rep_stats["Actual_Rows_Count"] = tot_tbl_recs_before_dup_removal["subs_cnt"]
    dict_aud_rep_stats["Duplicate_Rows_Count"] = tot_tbl_recs_before_dup_removal["subs_cnt"] - tot_tbl_recs_after_dup_removal["subs_cnt"]
    dict_aud_rep_stats["Total Missing Values"] = tot_missing_vals_subs
    dict_aud_rep_stats["Total Invalid Values"] = tot_invalid_vals_subs
    lst_aud_rep_stats.append(dict_aud_rep_stats.copy())
    dict_aud_rep_stats.clear()

    dict_aud_rep_stats["File_Name"] = "plans.csv"
    dict_aud_rep_stats["Actual_Rows_Count"] = tot_tbl_recs_before_dup_removal["plans_cnt"]
    dict_aud_rep_stats["Duplicate_Rows_Count"] = tot_tbl_recs_before_dup_removal["plans_cnt"] - tot_tbl_recs_after_dup_removal["plans_cnt"]
    dict_aud_rep_stats["Total Missing Values"] = 0
    dict_aud_rep_stats["Total Invalid Values"] = 0
    lst_aud_rep_stats.append(dict_aud_rep_stats.copy())
    dict_aud_rep_stats.clear()

    dict_aud_rep_stats["File_Name"] = "monthly_usage.csv"
    dict_aud_rep_stats["Actual_Rows_Count"] = tot_tbl_recs_before_dup_removal["mon_usage_cnt"]
    dict_aud_rep_stats["Duplicate_Rows_Count"] = tot_tbl_recs_before_dup_removal["mon_usage_cnt"] - tot_tbl_recs_after_dup_removal["mon_usage_cnt"]
    dict_aud_rep_stats["Total Missing Values"] = 0
    dict_aud_rep_stats["Total Invalid Values"] = 0
    lst_aud_rep_stats.append(dict_aud_rep_stats.copy())
    dict_aud_rep_stats.clear()

    dict_aud_rep_stats["File_Name"] = "agents.csv"
    dict_aud_rep_stats["Actual_Rows_Count"] = tot_tbl_recs_before_dup_removal["agents_cnt"]
    dict_aud_rep_stats["Duplicate_Rows_Count"] = tot_tbl_recs_before_dup_removal["agents_cnt"] - tot_tbl_recs_after_dup_removal["agents_cnt"]
    dict_aud_rep_stats["Total Missing Values"] = 0
    dict_aud_rep_stats["Total Invalid Values"] = 0
    lst_aud_rep_stats.append(dict_aud_rep_stats.copy())
    dict_aud_rep_stats.clear()

    dict_aud_rep_stats["File_Name"] = "ticket_store.json"
    dict_aud_rep_stats["Actual_Rows_Count"] = tot_tbl_recs_before_dup_removal["tkts_cnt"]
    dict_aud_rep_stats["Duplicate_Rows_Count"] = tot_tbl_recs_before_dup_removal["tkts_cnt"] - tot_tbl_recs_after_dup_removal["tkts_cnt"]
    dict_aud_rep_stats["Total Missing Values"] = tot_missing_vals_tkts
    dict_aud_rep_stats["Total Invalid Values"] = tot_invalid_vals_tkts
    lst_aud_rep_stats.append(dict_aud_rep_stats.copy())
    dict_aud_rep_stats.clear()

    # Use context manager to safely open and auto-close the DB connection
    db_path = os.path.join("data", "care.db")
    with closing(sqlite3.connect(db_path)) as db_conn:
        with db_conn:
            with closing(db_conn.cursor()) as cursor:
                for table in ("subscribers", "plans", "monthly_usage", "agents", "tickets"):
                    cursor.execute(f"DELETE FROM {table}")

        df_subs.to_sql("subscribers", db_conn, if_exists="append", index=False)
        df_plans.to_sql("plans", db_conn, if_exists="append", index=False)
        df_usage.to_sql("monthly_usage", db_conn, if_exists="append", index=False)
        df_agents.to_sql("agents", db_conn, if_exists="append", index=False)
        df_tickets.to_sql("tickets", db_conn, if_exists="append", index=False)
      
    print(f"Loaded monthly_usage.csv with shape: {df_usage.shape} into monthly_usage table.")
    print(f"Loaded plans.csv with shape: {df_plans.shape} into plans table.")
    print(f"Loaded raw_subscribers.csv with shape: {df_subs.shape} into subscribers table.")
    print(f"Loaded agents.csv with shape: {df_agents.shape} into agents table.")
    print(f"Loaded ticket_store.json with shape: {df_tickets.shape} into tickets table.")

    #Write to outputs\ingest_report.json file.
    os.makedirs("outputs", exist_ok=True)
    file_path = os.path.join("outputs", "ingest_report.json")

    fmt_msg1 = f"Total record counts before duplicates removal: {tot_tbl_recs_before_dup_removal}"
    fmt_msg2 = f"Total record counts after duplicates removal: {tot_tbl_recs_after_dup_removal}"

    with open(file_path, "w", encoding="utf-8") as out_ing_rpt:
        json.dump(fmt_msg1, out_ing_rpt, indent=4)
        out_ing_rpt.write("\n")
        json.dump(fmt_msg2, out_ing_rpt, indent=4)
        out_ing_rpt.write("\n")

    #Write to outputs/audit_report.csv file.
    file_path = os.path.join("outputs", "audit_report.csv")
    
    csv_header_cols = ["File_Name", "Actual_Rows_Count", "Duplicate_Rows_Count", "Total Missing Values","Total Invalid Values"]
    with open(file_path, "w", newline="", encoding="utf-8") as out_aud_rep:
        writer = csv.DictWriter(out_aud_rep, fieldnames=csv_header_cols)
        writer.writeheader()
        writer.writerows(lst_aud_rep_stats)

    #Write the rejected rows from raw_subscribers.csv(as plan_id is missing in plans.csv) to outputs/rejected_rows.csv
    file_path = os.path.join("outputs", "rejected_rows.csv")
    df_subs_with_invalid_planid.to_csv(file_path,index=False)

if __name__ == '__main__':
    ingest_data()