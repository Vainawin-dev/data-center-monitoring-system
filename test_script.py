import sqlite3
import pandas as pd
import os

# --- Configuration ---
DB_NAME = "log.db"
REPORT_FILE = "test_report.txt"
EXPECTED_COLUMNS = ['timestamp', 'cpu_percent', 'memory_percent', 'disk_percent', 'ping_status']

def run_system_test():
    """
    Test the entire system, verify the accuracy of the database and internal data,
    and generate a report in the file 'test_report.txt'.
    """
    # Open the file for writing the report. 
    report_file = open(REPORT_FILE, "w")
    
    # A function that helps with printing both on the console and to a file.
    def log_and_print(message, file=None):
        print(message)
        if file:
            file.write(message + "\n")

    log_and_print("🔍 Running Full System Test...", report_file)

    # Set default values ​​for test results.ดสอบ
    test_passed = True
    total_records = 0
    missing_values_summary = {}
    invalid_records_summary = {'cpu': 0, 'memory': 0, 'disk': 0}
    df = None 

    # --- Step 1: Verify the existence of the database ---
    if not os.path.exists(DB_NAME):
        log_and_print(f"❌ Database not found. Please ensure '{DB_NAME}' exists.", report_file)
        test_passed = False
    else:
        log_and_print("✅ Database file found.", report_file)

        # --- Step 2: Check the contents of the system_logs table ---
        try:
            conn = sqlite3.connect(DB_NAME)
            
            # Load data from the system_logs table into a DataFrame
            df = pd.read_sql_query("SELECT * FROM system_logs", conn)
            total_records = len(df)
            log_and_print(f"✅ Loaded {total_records} records from system_logs.", report_file)

            if df.empty:
                log_and_print("⚠️ No records found in the 'system_logs' table. Cannot proceed with further tests.", report_file)
                test_passed = False
            else:
                # --- Step 3: Check for data completeness (columns, empty values) ---
                # 3.1 Check for missing columns.
                missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
                if missing_cols:
                    log_and_print(f"❌ Missing columns detected: {', '.join(missing_cols)}", report_file)
                    test_passed = False
                else:
                    log_and_print("✅ Column check passed.", report_file)

                # 3.2 Check for null values
                missing_values = df[EXPECTED_COLUMNS].isnull().sum()
                if missing_values.any():
                    log_and_print("❌ Missing or null values detected.", report_file)
                    test_passed = False
                    for col, count in missing_values.items():
                        if count > 0:
                            missing_values_summary[col] = count
                            log_and_print(f"   - Missing values in '{col}': {count}", report_file)
                else:
                    log_and_print("✅ No missing values detected.", report_file)

                # --- Step 4: Simulate data integrity checks for the dashboard ---
                invalid_cpu = df[(df['cpu_percent'] < 0) | (df['cpu_percent'] > 100)]
                invalid_memory = df[(df['memory_percent'] < 0) | (df['memory_percent'] > 100)]
                invalid_disk = df[(df['disk_percent'] < 0) | (df['disk_percent'] > 100)]

                invalid_records_summary['cpu'] = len(invalid_cpu)
                invalid_records_summary['memory'] = len(invalid_memory)
                invalid_records_summary['disk'] = len(invalid_disk)

                if any(invalid_records_summary.values()):
                    log_and_print("❌ System metrics found outside the valid range (0-100).", report_file)
                    test_passed = False
                    for metric, count in invalid_records_summary.items():
                        if count > 0:
                            log_and_print(f"   - Invalid {metric.capitalize()} records: {count}", report_file)
                else:
                    log_and_print("✅ All system metrics within valid range (0–100).", report_file)

            conn.close()

        except Exception as e:
            log_and_print(f"❌ Database connection or query failed: {e}", report_file)
            test_passed = False

    # --- Step 5: Print the test results summary ---
    log_and_print("\n===== Test Summary =====", report_file)
    log_and_print(f"Total Records: {total_records}", report_file)
    
    # Calculate all empty values ​​from the summary
    total_missing = sum(missing_values_summary.values())
    log_and_print(f"Total Missing Values: {total_missing}", report_file)
    
    log_and_print(f"Invalid CPU Records: {invalid_records_summary['cpu']}", report_file)
    log_and_print(f"Invalid Memory Records: {invalid_records_summary['memory']}", report_file)
    log_and_print(f"Invalid Disk Records: {invalid_records_summary['disk']}", report_file)
    
    if test_passed:
        log_and_print("\n🟢 System validation complete. All checks passed.", report_file)
    else:
        log_and_print("\n🔴 System validation complete. Issues were found. Please review the report.", report_file)
        
    # Close the report file
    report_file.close()
    log_and_print(f"\n📄 Test report saved to '{REPORT_FILE}'.")

if __name__ == "__main__":
    run_system_test()