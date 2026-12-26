# charts.py
import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

DB_PATH = os.path.join("data", "care.db")

def LoadTickets():
    print("Generating visual analytic plots...")
    if not os.path.exists(DB_PATH):
        print("Database file is missing.")
        return None

    conn = sqlite3.connect(DB_PATH)
    df_tickets = pd.read_sql_query("SELECT * FROM tickets", conn)
    conn.close()

    if df_tickets.empty:
        print("Tickets dataset is empty.")
        return None
    
    return df_tickets


def chart_city_bar():
    df_tkts = LoadTickets()
    if df_tkts is None or df_tkts.empty:
        return
    
    df_tickets = df_tkts
    lst_metro_cities = ["Delhi", "Mumbai", "Kolkata", "Chennai"]
    # Filter data to only include the target metro cities
    df_metro = df_tickets[df_tickets['city'].isin(lst_metro_cities)]
    
    if df_metro.empty:
        print("No metro city data available for plotting.")
        return
        
    # Group by city and calculate mean resolution hours
    metro_means = df_metro.groupby('city')['resolution_hours'].mean().reindex(lst_metro_cities).reset_index()
    
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 8))
    sns.barplot(data=metro_means, x="city", y="resolution_hours", hue="city", palette="Set2", legend=False)
    plt.title("Mean Resolution Hours of Metro Cities")
    plt.xlabel("City")
    plt.ylabel("Mean Resolution Hours")
    plt.tight_layout()
    #plt.savefig(os.path.join("outputs/plots", "chart_city_bar.png"), dpi=300)
    return plt.gcf()
    
def chart_resolution_hist():
    
    df_tkts = LoadTickets()
    if df_tkts is None or df_tkts.empty:
        return
    
    df_tickets = df_tkts
    
    plt.figure(figsize=(10, 8))
    sns.displot(data=df_tickets, x="resolution_hours", kind="hist", kde=True)
    plt.title("Ticket resolution hours distribution")
    plt.xlabel("Resolution Hours")
    plt.ylabel("Count")
    plt.tight_layout()
    #plt.savefig(os.path.join("outputs/plots", "chart_resolution_hist.png"), dpi=300)
    return plt.gcf()

def chart_corr_heatmap():
    df_subs_features = pd.read_csv("outputs/subscriber_features.csv")
    if df_subs_features is not None:
        df_subs_features = df_subs_features.corr(numeric_only=True)

    corr_matrix = df_subs_features
   
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix,annot=True,fmt='.2f',cmap='coolwarm',vmin=-1,vmax=1,square=True,linewidth=0.5)
    plt.title("Feature Correlation Heatmap")
    #plt.savefig(os.path.join("outputs/plots", "chart_corr_heatmap.png"), dpi=300)
    return plt.gcf()

def generate_visualizations():
    df_tkts = LoadTickets()
    if df_tkts is not None:
        # Generate a bar chart for the four metro cities-wise mean resolution hours.
        chart_city_bar(df_tkts)
        # Generate a histogram chart for resolution hours distribution.
        chart_resolution_hist(df_tkts)
        
    # Generate features correlation hearmap.
    df_subs_features = pd.read_csv("outputs/subscriber_features.csv")
    if df_subs_features is not None:
        df_subs_features = df_subs_features.corr(numeric_only=True)
        chart_corr_heatmap(df_subs_features)

if __name__ == '__main__':
    #generate_visualizations()
    print("Visualizations generated successfully inside the 'outputs/plots' folder.")
