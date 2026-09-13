# DCT-Final-Project

# 📊 Data Center Monitoring System

A comprehensive system designed for monitoring, logging, and reporting on the health of a data center in real-time.

---

## 🚀 Features

* **Real-time Monitoring:** Tracks critical metrics including CPU, Memory, Disk usage, and network ping status.
* **Interactive Dashboard:** A user-friendly interface built with **Streamlit**, featuring secure login, dynamic charts, and configuration settings.
* **Smart Alerting:** Automatically logs alerts when system metrics exceed pre-defined safety thresholds.
* **Reporting & Export:** Generates detailed summary reports and supports data export for offline analysis.
* **Integrity Testing:** Includes built-in scripts to validate system health and data consistency.

---

## 📂 Project Structure

```text
├── app.py              # Main Streamlit application (UI & Dashboard)
├── data_logger.py      # Script for system data collection and logging
├── report_generator.py # Script for generating automated text reports
├── test_script.py      # Validation script for system integrity
├── database_setup.py   # Database initialization script
├── log.db              # SQLite database (Auto-generated)
<<<<<<< HEAD
└── requirements.txt    # List of Python dependencies
=======
└── requirements.txt    # List of Python dependencies
>>>>>>> 32397ac (Add system files and monitoring scripts)
