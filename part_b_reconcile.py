import os
import sqlite3
import pandas as pd
import json
import csv

DB_PATH = os.path.join("data", "care.db")
SUBSCRIBERS_CSV = os.path.join("data", "raw_subscribers.csv")

def run_reconciliation():
    sql_integrity_error_msg = ""
    lst_constraints_tests = []
    dict_cons_tests = {"constraint_name": "","constraint_status": "","constraint_message": ""}

    print("Running database reconciliation checks...")
    if not os.path.exists(DB_PATH) or not os.path.exists(SUBSCRIBERS_CSV):
        print("Error: Missing source file or database to reconcile.")
        return

    df_csv = pd.read_csv(SUBSCRIBERS_CSV)
    csv_count = len(df_csv)

    conn = sqlite3.connect(DB_PATH)
    
    conn.execute("PRAGMA foreign_keys = ON;") #Enable foreign_keys constraint enforcement on this db connection.
    
    #UNIQUE CONSTRAINT ERROR: Inserting a subscriber_id that already exists in the subscribers table.
    sql = "INSERT INTO subscribers(subscriber_id,name,phone,city,plan_id,contract,tenure_months,monthly_charges_inr,total_billed_inr,support_calls_30d,autopay,signup_date,last_updated,cancellation_reason,retention_offer_declined,churned) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

    try:
        conn.execute(sql,('S0593','Dummy_User','9999999999','Hyderabad','P05','One-Year',22,599,15233,5,'Yes','2024-03-03','2026-10-31','poor network',1,1))
        conn.commit()
    except sqlite3.IntegrityError as e:
        dict_cons_tests["constraint_name"] = "UNIQUE CONSTRAINT (Duplicate subscriber_id)"
        dict_cons_tests["constraint_status"] = "Failed"
        dict_cons_tests["constraint_message"] = f"{e}"
        lst_constraints_tests.append(dict_cons_tests.copy())
        dict_cons_tests.clear()
        conn.rollback()

    #FOREIGN KEY CONSTRAINT ERROR: Inserting a plan_id that doesn't exist in the plans table.
    sql = "INSERT INTO subscribers(subscriber_id,name,phone,city,plan_id,contract,tenure_months,monthly_charges_inr,total_billed_inr,support_calls_30d,autopay,signup_date,last_updated,cancellation_reason,retention_offer_declined,churned) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

    try:
        conn.execute(sql,('S0000001','Dummy_User','9999999999','Hyderabad','P9999','One-Year',22,599,15233,5,'Yes','2024-03-03','2026-10-31','poor network',1,1))
        conn.commit()
    except sqlite3.IntegrityError as e:
        dict_cons_tests["constraint_name"] = "FOREIGN KEY CONSTRAINT (subscribers.plan_id)"
        dict_cons_tests["constraint_status"] = "Failed"
        dict_cons_tests["constraint_message"] = f"{e} - subscribers.plan_id"
        lst_constraints_tests.append(dict_cons_tests.copy())
        dict_cons_tests.clear()
        conn.rollback()

    #FOREIGN KEY CONSTRAINT ERROR: Inserting an unknown subscriber_id into the tickets table.
    sql = "INSERT INTO tickets(ticket_id,subscriber_id,created_at,category,channel,priority,city,agent_id,resolution_hours,text) values (?,?,?,?,?,?,?,?,?,?)"

    try:
        conn.execute(sql,('T3585','S0000100','8-2-2026 8:01:00 AM','sim','call','High','Bengaluru','A05',18.7,'I lost my phone and sim yesterday. please block it and issue a replacement SIM'))
        conn.commit()
    except sqlite3.IntegrityError as e:
        dict_cons_tests["constraint_name"] = "FOREIGN KEY CONSTRAINT (tickets.subscriber_id)"
        dict_cons_tests["constraint_status"] = "Failed"
        dict_cons_tests["constraint_message"] = f"{e} - tickets.subscriber_id"
        lst_constraints_tests.append(dict_cons_tests.copy())
        dict_cons_tests.clear()
        conn.rollback()

    #UNIQUE CONSTRAINT ERROR: Inserting a phone# that already exists in the subscribers table.
    sql = "INSERT INTO subscribers(subscriber_id,name,phone,city,plan_id,contract,tenure_months,monthly_charges_inr,total_billed_inr,support_calls_30d,autopay,signup_date,last_updated,cancellation_reason,retention_offer_declined,churned) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

    try:
        conn.execute(sql,('S9999','Dummy_User','9930024422','Hyderabad','P05','One-Year',22,599,15233,5,'Yes','2024-03-03','2026-10-31','poor network',1,1))
        conn.commit()
    except sqlite3.IntegrityError as e:
        dict_cons_tests["constraint_name"] = "UNIQUE CONSTRAINT(Duplicate Phone#)"
        dict_cons_tests["constraint_status"] = "Failed"
        dict_cons_tests["constraint_message"] = f"{e}"
        lst_constraints_tests.append(dict_cons_tests.copy())
        dict_cons_tests.clear()
        conn.rollback()

    #NOT NULL CONSTRAINT ERROR: Inserting a NULL into name column in the subscribers table.
    sql = "INSERT INTO subscribers(subscriber_id,name,phone,city,plan_id,contract,tenure_months,monthly_charges_inr,total_billed_inr,support_calls_30d,autopay,signup_date,last_updated,cancellation_reason,retention_offer_declined,churned) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

    try:
        conn.execute(sql,('S9999',None,'9930024422','Hyderabad','P05','One-Year',22,599,15233,5,'Yes','2024-03-03','2026-10-31','poor network',1,1))
        conn.commit()
    except sqlite3.IntegrityError as e:
        dict_cons_tests["constraint_name"] = "NOT NULL CONSTRAINT(Inserting NULL into name column)"
        dict_cons_tests["constraint_status"] = "Failed"
        dict_cons_tests["constraint_message"] = f"{e}"
        lst_constraints_tests.append(dict_cons_tests.copy())
        dict_cons_tests.clear()
        conn.rollback()

    df_subs = pd.read_sql_query("SELECT * FROM subscribers", conn)
    db_subs_count = len(df_subs)

    df_plans = pd.read_sql_query("SELECT * FROM plans", conn)
    db_plans_count = len(df_plans)

    df_mon_usage = pd.read_sql_query("SELECT * FROM monthly_usage", conn)
    db_mon_usage_count = len(df_mon_usage)

    df_agents = pd.read_sql_query("SELECT * FROM agents", conn)
    db_agents_count = len(df_agents)

    df_tickets = pd.read_sql_query("SELECT * FROM tickets", conn)
    db_tickets_count = len(df_tickets)

    conn.close()

    mismatch = abs(csv_count - db_subs_count)
    passed = (mismatch == 0)

    db_counts = {
        "subs_count": db_subs_count,
        "plans_count": db_plans_count,
        "monthly_usage_count": db_mon_usage_count,
        "agents_count": db_agents_count,
        "tickets_count": db_tickets_count
    }

    os.makedirs("outputs", exist_ok=True)
    file_path = os.path.join("outputs","db_counts.csv")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(db_counts, f, indent=4)
    print(f"Successfully created db_counts.csv")

    file_path = os.path.join("outputs","constraint_tests.csv")
    col_headers = ["constraint_name","constraint_status","constraint_message"]
    with open(file_path,"w",encoding="utf-8") as const_tests_file:
       writer = csv.DictWriter(const_tests_file, fieldnames=col_headers)
       writer.writeheader()
       writer.writerows(lst_constraints_tests)
    print(f"Successfully created constraint_tests.csv")

if __name__ == '__main__':
    run_reconciliation()