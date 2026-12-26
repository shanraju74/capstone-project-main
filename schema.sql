-- Pure SQL definitions for the Subscriber Care and Billing relational database

DROP TABLE IF EXISTS monthly_usage;
DROP TABLE IF EXISTS subscribers;
DROP TABLE IF EXISTS plans;
DROP TABLE IF EXISTS agents;
DROP TABLE IF EXISTS tickets;

CREATE TABLE agents (
agent_id TEXT PRIMARY KEY,
agent_name TEXT NOT NULL UNIQUE,
city TEXT NOT NULL,
hours_before REAL NOT NULL CHECK(hours_before > 0),
hours_after REAL NOT NULL CHECK(hours_after > 0)
);

CREATE TABLE tickets (
ticket_id TEXT PRIMARY KEY,
subscriber_id TEXT NOT NULL,
created_at DATE DEFAULT (DATE('now')),
category TEXT NOT NULL,
channel TEXT NOT NULL,
priority TEXT NOT NULL,
city TEXT NOT NULL,
agent_id TEXT NOT NULL,
resolution_hours REAL NOT NULL CHECK(resolution_hours >= 0),
text TEXT NOT NULL,
FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id) ON DELETE CASCADE
);


CREATE TABLE plans (
    plan_id TEXT PRIMARY KEY,
    plan_name TEXT NOT NULL UNIQUE,
    line TEXT NOT NULL,
    monthly_price_inr REAL NOT NULL CHECK(monthly_price_inr >= 0),
    data_cap_gb INTEGER NOT NULL CHECK(data_cap_gb >= 0)
);

CREATE TABLE subscribers (
    subscriber_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    city TEXT  NOT NULL,
    plan_id TEXT NOT NULL,
    contract TEXT NOT NULL,
    tenure_months INTEGER NULL,
    monthly_charges_inr REAL NOT NULL CHECK(monthly_charges_inr >= 0),
    total_billed_inr REAL NOT NULL CHECK(total_billed_inr >= 0),
    support_calls_30d INTEGER DEFAULT 0,
    autopay TEXT NOT NULL,
    signup_date DATE DEFAULT (DATE('now')),
    last_updated DATE DEFAULT (DATE('now')),
    cancellation_reason TEXT NULL,
    retention_offer_declined INTEGER NOT NULL,
    churned INTEGER NOT NULL,
    FOREIGN KEY (plan_id) REFERENCES plans(plan_id)
);

CREATE TABLE monthly_usage (
    subscriber_id TEXT NOT NULL,
    month TEXT NOT NULL,
    data_gb REAL NOT NULL CHECK(data_gb >= 0),
    FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_subscribers_plan ON subscribers(plan_id);
CREATE INDEX IF NOT EXISTS idx_usage_subscriber ON monthly_usage(subscriber_id);
