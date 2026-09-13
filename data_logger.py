import psutil
import time
import sqlite3
import platform
import subprocess
import re
import random  
import math    
from datetime import datetime, timedelta

# --- Configuration ---
DB_NAME = "log.db"
CPU_THRESHOLD = 80.0
MEM_THRESHOLD = 85.0
DISK_THRESHOLD = 90.0
USE_SIMULATED_DATA = True # Set to False for real data

def get_system_info():
    """Collect real system data."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    ping_status, ping_time = ping_host("8.8.8.8")
    return (timestamp, cpu, memory, disk, ping_status, ping_time)

def get_simulated_system_info(i, total_points):
    """สร้างข้อมูลจำลองที่มีค่าสูงต่ำสลับเปลี่ยนกัน"""
    # Create data for the past 48 hours (288 data points, every 10 minutes).
    timestamp = (datetime.now() - timedelta(minutes=i*10)).strftime('%Y-%m-%d %H:%M:%S')
    
    # Create alternating high and low values ​​using a sine wave to make it look natural.
    import math
    # The base value is approximately 50-60%.
    cpu_base = 55
    mem_base = 65
    disk_base = 75
    
    # Use a sine wave to create high and low values.
    cpu_usage = round(cpu_base + 25 * math.sin(math.radians(i * 2)), 2)
    memory_usage = round(mem_base + 20 * math.sin(math.radians(i * 1.5)), 2)
    disk_usage = round(disk_base + 15 * math.sin(math.radians(i * 1)), 2)
    
    # Adds a little uncertainty.
    cpu_usage += round(random.uniform(-2, 2), 2)
    memory_usage += round(random.uniform(-2, 2), 2)
    disk_usage += round(random.uniform(-2, 2), 2)
    
    # Make sure the value is not lower than 0 or higher than 100.
    cpu_usage = max(0, min(100, cpu_usage))
    memory_usage = max(0, min(100, memory_usage))
    disk_usage = max(0, min(100, disk_usage))

    # Random Ping status
    ping_status = "DOWN" if random.random() < 0.05 else "UP"
    ping_time = round(random.uniform(20, 50), 2) if ping_status == "UP" else -1
    
    return (timestamp, cpu_usage, memory_usage, disk_usage, ping_status, ping_time)

def ping_host(host):
    """Ping the host to check its network status."""
    try:
        command = ["ping", "-n", "1", host] if platform.system().lower() == "windows" else ["ping", "-c", "1", host]
        output = subprocess.check_output(command, universal_newlines=True, stderr=subprocess.STDOUT)
        ping_time = parse_ping_time(output)
        return ("UP", ping_time) if ping_time > 0 else ("DOWN", -1)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ("DOWN", -1)

def parse_ping_time(output):
    """Separate the ping time from the output."""
    try:
        pattern = r"Time[=<](\d+)ms" if platform.system().lower() == "windows" else r"time[=<](\d+\.?\d*)"
        match = re.search(pattern, output)
        return float(match.group(1)) if match else -1
    except Exception:
        return -1

def insert_log(data):
    """Add information to the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO system_logs (timestamp, cpu_percent, memory_percent, disk_percent, ping_status, ping_time) VALUES (?, ?, ?, ?, ?, ?)', data)
    conn.commit()
    conn.close()

def check_and_log_alerts(cpu, memory, disk, timestamp):
    """Check for values ​​exceeding the limit and log them in the alerts_log."""
    alerts = []
    if cpu > CPU_THRESHOLD:
        alerts.append(("CPU", cpu, CPU_THRESHOLD))
    if memory > MEM_THRESHOLD:
        alerts.append(("Memory", memory, MEM_THRESHOLD))
    if disk > DISK_THRESHOLD:
        alerts.append(("Disk", disk, DISK_THRESHOLD))
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    for alert_type, value, threshold in alerts:
        print(f"⚠️ ALERT: High {alert_type} usage! ({value}%)")
        cursor.execute("INSERT INTO alerts_log (timestamp, alert_type, current_value, threshold_value) VALUES (?, ?, ?, ?)",
                       (timestamp, alert_type, value, threshold))
    conn.commit()
    conn.close()
    return alerts

if __name__ == "__main__":
    mode = "SIMULATION" if USE_SIMULATED_DATA else "LIVE"
    print(f"Starting data logger in {mode} mode for 48 hours of data...")
    
    # Generate 288 data points (48 hours * 60 minutes / 10 minutes per point)
    total_points = 288 
    for i in range(total_points - 1, -1, -1): 
        system_info = get_simulated_system_info(i, total_points) if USE_SIMULATED_DATA else get_system_info()
        insert_log(system_info)
        print(f"Logged ({total_points - i}/{total_points}): {system_info[0]} | CPU: {system_info[1]:.2f}% | Mem: {system_info[2]:.2f}% | Disk: {system_info[3]:.2f}% | Ping: {system_info[4]}")
        
        check_and_log_alerts(system_info[1], system_info[2], system_info[3], system_info[0])
        
    print("Data logging finished.")