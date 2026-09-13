import sqlite3
import os
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

DB_NAME = "log.db"

def generate_summary_report():
    """Create a summary report and save it to a file."""
    if not os.path.exists(DB_NAME):
        print("Database not found.")
        return

    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM system_logs", conn)
    alerts_df = pd.read_sql_query("SELECT * FROM alerts_log", conn)
    conn.close()

    if df.empty:
        print("No data to report.")
        return

    report = f"""
    System Performance Summary
    Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    =====================================

    Total Records: {len(df)}
    
    CPU Metrics:
    - Average CPU Usage: {df['cpu_percent'].mean():.2f}%
    - Maximum CPU Usage: {df['cpu_percent'].max():.2f}%
    
    Memory Metrics:
    - Average Memory Usage: {df['memory_percent'].mean():.2f}%
    - Maximum Memory Usage: {df['memory_percent'].max():.2f}%

    Disk Metrics:
    - Average Disk Usage: {df['disk_percent'].mean():.2f}%
    - Maximum Disk Usage: {df['disk_percent'].max():.2f}%
    
    Alert History:
    - Total Alerts Logged: {len(alerts_df)}
    """
    
    with open("summary.txt", "w") as f:
        f.write(report)
    print("✅ Summary report generated and saved to summary.txt")
    print(report)

def simulate_email_alert(subject, message):
    """Simulate sending an email notification."""
    print("\n--- EMAIL ALERT SIMULATION ---")
    print(f"Subject: {subject}")
    print(f"Message: {message}")
    print("----------------------------\n")

if __name__ == "__main__":
    generate_summary_report()