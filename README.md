# 📊 Data Center Monitoring System

A monitoring and alert-logging system for server metrics (CPU, memory, disk, network ping) with an interactive Streamlit dashboard, SQLite storage and PDF/CSV reporting.

**中文簡介：** 以 Python、Streamlit 與 SQLite 開發的伺服器監控系統，可記錄 CPU、記憶體、磁碟使用率與網路狀態，超過門檻自動記錄警示，並提供儀表板與 PDF/CSV 報表匯出。

> **Data mode.** `data_logger.py` runs in **simulation mode** by default (`USE_SIMULATED_DATA = True`) and generates 48 hours of realistic sample data, so the dashboard can be demonstrated on any machine. Set it to `False` to log live metrics from the current machine with `psutil`.

---

## 🚀 Features

* **Real-time Monitoring:** Tracks critical system metrics including CPU, Memory, Disk usage, and network ping status.
* **Interactive Dashboard:** A user-friendly interface built with **Streamlit**, featuring a login page, dynamic charts, and configurable threshold settings.
* **Smart Alerting:** Automatically logs alerts to an SQLite database when system metrics exceed pre-defined safety thresholds.
* **Reporting & Export:** Generates detailed system summary reports and supports data export for offline analysis.
* **Integrity Testing:** Built-in scripts to validate system health and data consistency.

---

## 📁 Project Structure

```text
.
├── app.py                # Main Streamlit application (UI & Dashboard)
├── data_logger.py        # Script for system data collection and logging
├── report_generator.py   # Script for generating automated text reports
├── test_script.py        # Validation script for system integrity
├── database_setup.py     # Creates log.db and its tables
├── log.db                # SQLite database (generated locally, not committed)
└── requirements.txt      # List of Python dependencies
```
---

## 🛠️ Technical Stack
* Language: Python 3
* Dashboard / UI: Streamlit
* Database: SQLite3
* System Metrics: `psutil`
* Data Manipulation: Pandas

---

## 💻 Quick Start
1. Install dependencies (Python 3.9+)
```bash
pip install -r requirements.txt
```

2. Create the database and generate sample data
```bash
python database_setup.py
python data_logger.py
```

3. Set the dashboard login (credentials are read from environment variables, never stored in code)
```bash
export DCM_USERNAME=admin          # Windows PowerShell: $env:DCM_USERNAME="admin"
export DCM_PASSWORD=choose-a-password
```

4. Run the dashboard
```bash
streamlit run app.py
```

5. Optional: validate the data and write a text summary
```bash
python test_script.py        # writes test_report.txt
python report_generator.py   # writes summary.txt
```
