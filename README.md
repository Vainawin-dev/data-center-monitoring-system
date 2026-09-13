# 📊 Data Center Monitoring System

A comprehensive, real-time monitoring and alert logging system for Data Center infrastructure with an interactive Streamlit dashboard.

---

## 🚀 Features

* **Real-time Monitoring:** Tracks critical system metrics including CPU, Memory, Disk usage, and network ping status.
* **Interactive Dashboard:** A user-friendly interface built with **Streamlit**, featuring secure authentication, dynamic charts, and configurable threshold settings.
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
├── database_setup.py    # Database initialization script
├── log.db                # SQLite database (Auto-generated)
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
1. Install Dependencies
```bash
pip install -r requirements.txt
```

2. Initialize Database
```bash
python database_setup.py
```

3. Run Monitoring Dashboard
```bash
streamlit run app.py
```
