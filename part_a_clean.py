import os
import sqlite3
import pandas as pd
import json

DB_PATH = os.path.join("data", "care.db")

def run_cleansing():
    print("Starting Data Cleansing pipeline...")
    if not os.path.exists(DB_PATH):
        print("Database file missing.")
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    df_subs = pd.read_sql_query("SELECT * FROM subscribers", conn)
        
    initial_count = len(df_subs)
    
    # Generate reports directory and CSV as requested by downstream specs
    os.makedirs(os.path.join("data", "clean"), exist_ok=True)

    # Fill missing critical values and format columns as specs.
    tenure_months_median = df_subs['tenure_months'].median()
    df_subs['tenure_months'] = df_subs['tenure_months'].fillna(tenure_months_median)
    df_subs['support_calls_30d'] = df_subs['support_calls_30d'].fillna(0)
    df_subs['name'] = df_subs['name'].str.strip().str.title()
    df_subs['phone'] = df_subs['phone'].str.strip().str[-10:]
    df_subs['contract'] = df_subs['contract'].str.strip().str.lower().str.replace('mnth','month',regex=False)
    df_subs['contract'] = df_subs['contract'].str.replace(' ','-',regex=False)
    df_subs['city'] = df_subs['city'].str.strip().str.title()
         
    # Export cleaned results table to SQLite database
    cursor.execute("DELETE FROM subscribers")
    conn.commit()

    df_subs.to_sql("subscribers", conn, if_exists="append", index=False)
    df_subs_cleaned = pd.read_sql_query("SELECT * FROM subscribers", conn)
    
    df_subs_cleaned.to_csv(os.path.join("data", "clean", "subscribers.csv"), index=False)
    
    # Read usage and plans tables to export to the requested clean directory
    df_usage = pd.read_sql_query("SELECT * FROM monthly_usage", conn)
    df_usage.to_csv(os.path.join("data", "clean", "monthly_usage.csv"), index=False)

    df_tickets = pd.read_sql_query("SELECT * FROM tickets", conn)
    df_tickets.to_csv(os.path.join("data", "clean", "tickets.csv"), index=False)
    
    conn.close()
        
if __name__ == '__main__':
    run_cleansing()