import streamlit as st
import sqlite3
import pandas as pd
import os
import plotly.express as px
from datetime import datetime, timedelta
import time
from fpdf import FPDF
import platform
import psutil

# --- Configuration ---
DB_NAME = "log.db"
PAGE_CONFIG = {"page_title": "Data Center Monitoring", "layout": "wide"}
st.set_page_config(**PAGE_CONFIG)

# --- Theme Manager ---
def get_theme():
    """A function for retrieving color values ​​based on the selected theme."""
    theme = st.session_state.get('theme', 'Light')
    if theme == 'Dark':
        return {
            "primaryColor": "#FF6B6B",
            "backgroundColor": "#0E1117",
            "secondaryBackgroundColor": "#262730",
            "textColor": "#FAFAFA",
            "chart_bg": "#262730",
            "chart_grid": "#484A52",
            "chart_text": "#FAFAFA",
        }
    else: # Default Light Theme
        return {
            "primaryColor": "#FF6B6B",
            "backgroundColor": "#FFFFFF",
            "secondaryBackgroundColor": "#F0F2F6",
            "textColor": "#262730",
            "chart_bg": "#FFFFFF",
            "chart_grid": "#E0E0E0",
            "chart_text": "#262730",
        }

def set_page_style():
    """A function for inserting CSS to change the color of a webpage."""
    theme = get_theme()
    st.markdown(f"""
    <style>
        .stApp {{
            background-color: {theme['backgroundColor']};
            color: {theme['textColor']};
        }}
        .stSidebar {{
            background-color: {theme['secondaryBackgroundColor']};
        }}
        /* Adjust the color of the text */
        h1, h2, h3, h4, h5, h6 {{
            color: {theme['textColor']} !important;
        }}
        p, div, span, label {{
            color: {theme['textColor']} !important;
        }}
        /* Adjust the background color of various widgets */
        .stDataFrame {{
            background-color: {theme['secondaryBackgroundColor']};
        }}
        .stSelectbox > div > div > select {{
            background-color: {theme['secondaryBackgroundColor']};
            color: {theme['textColor']};
        }}
        .stSlider > div > div > div {{
            background-color: {theme['primaryColor']};
        }}
        
        /* Adjust the colors of buttons such as Login, Save, and Logout */
        .stButton > button {{
            background-color: {theme['secondaryBackgroundColor']};
            color: {theme['textColor']};
            border-color: {theme['primaryColor']};
        }}
        .stButton > button:hover {{
            background-color: {theme['primaryColor']};
            color: {theme['backgroundColor']};
            border-color: {theme['primaryColor']};
        }}

        /* --- Add this section to fix the button Download issue --- */
        /* Change the color of the Download button */
        .stDownloadButton > button {{
            background-color: {theme['secondaryBackgroundColor']};
            color: {theme['textColor']};
            border-color: {theme['primaryColor']};
        }}
        /* Add an effect when the mouse hovers over the Download button */
        .stDownloadButton > button:hover {{
            background-color: {theme['primaryColor']};
            color: {theme['backgroundColor']};
            border-color: {theme['primaryColor']};
        }}
    </style>
    """, unsafe_allow_html=True)


# --- Database Helper ---
def get_db_connection():
    if not os.path.exists(DB_NAME):
        st.error(f"Database '{DB_NAME}' not found. Please run `database_setup.py` and `data_logger.py` first.")
        st.stop()
    return sqlite3.connect(DB_NAME)

# --- Session State Initialization ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "cpu_threshold" not in st.session_state:
    st.session_state.cpu_threshold = 80
if "memory_threshold" not in st.session_state:
    st.session_state.memory_threshold = 85
if "disk_threshold" not in st.session_state:
    st.session_state.disk_threshold = 90
if "theme" not in st.session_state:
    st.session_state.theme = 'Light' # The default is Light Mode

# --- Login Page ---
def show_login():
    st.title("🔐 Secure Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    if st.button("Login"):
        # Check if the username ends with "-admin".
        if not username.endswith("-admin"):
            st.error("❌ The username must always have -admin at the end.")
        # If so, please check if the username is correct.
        elif username != "BiAn-admin":
            st.error("❌ Incorrect username. Please enter again.")
        else:
            # The username is correct. Please check the password.
            if password == "785079":
                st.success("Login successful! Redirecting...")
                with st.spinner("Preparing your dashboard..."):
                    time.sleep(2)
                st.session_state.logged_in = True
                st.rerun()
            else:
                # The username is correct, but the password is wrong.
                st.error("❌ The password is incorrect.")
                st.info("💡 **Hint:** Your password is your student ID.")
            
    # --- Add a "forgot password" section. ---
    st.markdown("---")
    st.markdown("Forgotten your password? Contact the system administrator for assistance.")
    
    # Create a clickable link and open it in a new tab.
    st.markdown(
        '<a href="https://admin-center.dct/support" target="_blank">🔗 Contact Admin Center (DCT)</a>', 
        unsafe_allow_html=True
    )
# --- Main App Logic ---
def main_app():
    # Call a function to set the color each time the webpage loads.
    set_page_style() 
    theme = get_theme()
    conn = get_db_connection()
    
    # --- Sidebar Navigation ---
    with st.sidebar:
        st.title("📂 Navigation")
        page = st.radio("Go to", ["Dashboard", "Reports", "System Information", "Configuration", "About"])
        st.markdown(f"**Welcome, BiAn!**")
        
        # --- NEW: Dark Mode Toggle ---
        st.markdown("---")
        st.subheader("🎨 Theme")
        selected_theme = st.radio(
            "Choose a theme",
            ('Light', 'Dark'),
            index=0 if st.session_state.theme == 'Light' else 1
        )
        if selected_theme != st.session_state.theme:
            st.session_state.theme = selected_theme
            st.rerun() # Restart the game for the theme to change immediately.

        if st.button("🚪 Logout"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.session_state.logged_in = False
            st.session_state.cpu_threshold = 80
            st.session_state.memory_threshold = 85
            st.session_state.disk_threshold = 90
            st.session_state.theme = 'Light' # Reset theme to default.
            st.rerun()
    
        # --- Page Selection Logic ---
    if page == "Dashboard":
        st.title("🖥️ System Monitoring Dashboard")
        
        df = pd.read_sql_query("SELECT * FROM system_logs ORDER BY timestamp DESC", conn)
        if df.empty:
            st.warning("No data found. Please run `data_logger.py` to populate the database.")
            return

        df['timestamp'] = pd.to_datetime(df['timestamp'])
        # Sort the data chronologically from oldest to newest for accurate filtering.
        df = df.sort_values(by='timestamp', ascending=True) 
        
        # Retrieving the latest data (since it's sorted from oldest to newest, the last row is the most recent).
        latest = df.iloc[-1]

        # --- Add a part of Performance Benchmarking ---
        st.subheader("📊 Performance Benchmark (vs. Last 24 Hours)")
        
        # Set a time period for comparison (the past 24 hours).
        benchmark_hours = 24
        benchmark_time = datetime.now() - timedelta(hours=benchmark_hours)
        
        # Filter data to only the past 24 hours.
        benchmark_df = df[df['timestamp'] >= benchmark_time]
        
        if not benchmark_df.empty:
            # Calculate the average over a specified period.
            avg_cpu_bench = benchmark_df['cpu_percent'].mean()
            avg_mem_bench = benchmark_df['memory_percent'].mean()
            avg_disk_bench = benchmark_df['disk_percent'].mean()
            
            # Display results in Metrics format with Delta (difference value).
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    label="CPU Usage",
                    value=f"{latest['cpu_percent']:.2f}%",
                    delta=f"{latest['cpu_percent'] - avg_cpu_bench:.2f}%",
                    delta_color="inverse" # Green = Better than average, Red = Worse than average.
                )
            with col2:
                st.metric(
                    label="Memory Usage",
                    value=f"{latest['memory_percent']:.2f}%",
                    delta=f"{latest['memory_percent'] - avg_mem_bench:.2f}%",
                    delta_color="inverse"
                )
            with col3:
                st.metric(
                    label="Disk Usage",
                    value=f"{latest['disk_percent']:.2f}%",
                    delta=f"{latest['disk_percent'] - avg_disk_bench:.2f}%",
                    delta_color="inverse"
                )
            st.caption("💡 **Delta** shows the difference from the 24-hour average (🟢 better, 🔴 worse).")
        else:
            st.info("No data is available in the past 24 hours; therefore, performance cannot be compared.")

        st.markdown("---") 

        # --- Current status display (Threshold Alerts) ---
        st.subheader("🚨 Current Status vs. Thresholds")
        col1, col2, col3 = st.columns(3)
        col1.metric("CPU Usage", f"{latest['cpu_percent']:.2f}%", "⚠️" if latest['cpu_percent'] > st.session_state.cpu_threshold else "✅")
        col2.metric("Memory Usage", f"{latest['memory_percent']:.2f}%", "⚠️" if latest['memory_percent'] > st.session_state.memory_threshold else "✅")
        col3.metric("Disk Usage", f"{latest['disk_percent']:.2f}%", "⚠️" if latest['disk_percent'] > st.session_state.disk_threshold else "✅")

        # --- Charts ---
        st.subheader("📈 System Metrics Over Time")
        chart_df = df.melt(id_vars=['timestamp'], value_vars=['cpu_percent', 'memory_percent', 'disk_percent'], var_name='Metric', value_name='Usage (%)')
        
        # Send color values ​​from Theme Manager to Plotly graph.
        theme = get_theme()
        fig = px.line(chart_df, x='timestamp', y='Usage (%)', color='Metric', title="Resource Utilization")
        fig.update_layout(
            plot_bgcolor=theme['chart_bg'],
            paper_bgcolor=theme['chart_bg'],
            font_color=theme['chart_text'],
            xaxis=dict(gridcolor=theme['chart_grid']),
            yaxis=dict(gridcolor=theme['chart_grid'])
        )
        st.plotly_chart(fig, use_container_width=True)

    elif page == "Reports":
        st.title("📊 Log Analysis & Reporting")
        df = pd.read_sql_query("SELECT * FROM system_logs ORDER BY timestamp DESC", conn)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # --- Create data for PDF ---
        avg_cpu = df['cpu_percent'].mean()
        avg_mem = df['memory_percent'].mean()
        avg_disk = df['disk_percent'].mean()
        
        st.subheader("🔑 Key Metrics")
        col1, col2, col3 = st.columns(3)
        col1.metric("Avg CPU", f"{avg_cpu:.2f}%")
        col2.metric("Avg Memory", f"{avg_mem:.2f}%")
        col3.metric("Avg Disk", f"{avg_disk:.2f}%")

        st.subheader("🗃️ Full Log Data")
        st.dataframe(df, use_container_width=True)

        st.subheader("📤 Export Options")
        
        # --- Button Download CSV ---
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📄 Download as CSV", csv, "system_logs.csv", "text/csv")

        # --- Function create PDF ---
        def create_pdf_report():
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", 'B', 16)
            
            # Report Topic
            pdf.cell(0, 10, 'System Log Analysis Report', ln=1, align='C')
            pdf.ln(5)
            
            pdf.set_font("Arial", '', 12)
            pdf.cell(0, 10, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=1, align='C')
            pdf.ln(10)

            # Summary of Information
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, 'Summary Metrics', ln=1)
            pdf.set_font("Arial", '', 12)
            pdf.cell(60, 10, f'Average CPU Usage:', 0, 0)
            pdf.cell(40, 10, f'{avg_cpu:.2f}%', 0, 1)
            pdf.cell(60, 10, f'Average Memory Usage:', 0, 0)
            pdf.cell(40, 10, f'{avg_mem:.2f}%', 0, 1)
            pdf.cell(60, 10, f'Average Disk Usage:', 0, 0)
            pdf.cell(40, 10, f'{avg_disk:.2f}%', 0, 1)
            pdf.ln(10)

            # The complete data table is shown below.
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, 'Full Log Data', ln=1)
            
            # Create table
            pdf.set_font("Arial", 'B', 8)
            col_width = (pdf.w - 20) / 6 # Column width
            headers = df.columns.tolist()
            for header in headers:
                pdf.cell(col_width, 10, str(header), border=1, align='C')
            pdf.ln()
            
            pdf.set_font("Arial", '', 8)
            for index, row in df.iterrows():
                # Limit the display to the first 50 rows to prevent the file from becoming too large.
                if index >= 50:
                    pdf.cell(0, 10, '... (data truncated)', border=1)
                    pdf.ln()
                    break
                for item in row:
                    pdf.cell(col_width, 10, str(item), border=1)
                pdf.ln()
            
            return pdf.output(dest='S').encode('latin-1')

        # --- Button Download PDF ---
        try:
            pdf_bytes = create_pdf_report()
            st.download_button(
                label="📕 Download as PDF",
                data=pdf_bytes,
                file_name="system_report.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"Could not generate PDF: {e}")
            st.info("Please ensure 'fpdf' library is installed (`pip install fpdf`).")

    elif page == "System Information":
        st.title("🖥️ System Information")
        st.markdown("Hardware and software details of the monitoring server.")

        # --- Displays operating system information and CPU ---
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("💻 Operating System")
            st.info(f"**OS:** {platform.system()} {platform.release()}")
            st.info(f"**Version:** {platform.version()}")
            st.info(f"**Architecture:** {platform.machine()}")
            
            st.subheader("🔧 CPU")
            st.info(f"**Processor:** {platform.processor()}")
            st.info(f"**Physical Cores:** {psutil.cpu_count(logical=False)}")
            st.info(f"**Logical Cores:** {psutil.cpu_count(logical=True)}")

        # --- Display memory and disk information. ---
        with col2:
            st.subheader("💾 Memory (RAM)")
            mem = psutil.virtual_memory()
            st.metric("Total RAM", f"{mem.total / (1024**3):.2f} GB")
            st.metric("Available RAM", f"{mem.available / (1024**3):.2f} GB")
            st.metric("Used RAM", f"{mem.used / (1024**3):.2f} GB ({mem.percent}%)")
            
            st.subheader("💿 Disk")
            disk = psutil.disk_usage('/') # Check the main disk (root)
            st.metric("Total Space", f"{disk.total / (1024**3):.2f} GB")
            st.metric("Used Space", f"{disk.used / (1024**3):.2f} GB ({(disk.used/disk.total)*100:.1f}%)")
            st.metric("Free Space", f"{disk.free / (1024**3):.2f} GB")

        # --- Display network information ---
        st.subheader("🌐 Network")
        hostname = st.text_input("Hostname", platform.node(), disabled=True)
        st.info("This is the name of the current machine on the network.")

    elif page == "Configuration":
        st.title("⚙️ System Configuration")
        st.subheader("Adjust Alert Thresholds")
        
        DEFAULT_CPU, DEFAULT_MEM, DEFAULT_DISK = 80, 85, 90
        
        new_cpu = st.slider("CPU Alert Threshold (%)", 0, 100, int(st.session_state.cpu_threshold))
        new_mem = st.slider("Memory Alert Threshold (%)", 0, 100, int(st.session_state.memory_threshold))
        new_disk = st.slider("Disk Alert Threshold (%)", 0, 100, int(st.session_state.disk_threshold))
        
        col_save, col_reset = st.columns(2)
        with col_save:
            if st.button("💾 Save Configuration", use_container_width=True):
                st.session_state.cpu_threshold = new_cpu
                st.session_state.memory_threshold = new_mem
                st.session_state.disk_threshold = new_disk
                st.success("✅ Configuration saved successfully!")
                st.balloons()
        with col_reset:
            if st.button("🔄 Reset to Defaults", use_container_width=True):
                st.session_state.cpu_threshold = DEFAULT_CPU
                st.session_state.memory_threshold = DEFAULT_MEM
                st.session_state.disk_threshold = DEFAULT_DISK
                st.warning("Thresholds have been reset to default values.")
                st.rerun()
        
        st.markdown("---")
        st.subheader("📋 Current Settings")
        st.info(f"""
        **CPU Threshold:** {st.session_state.cpu_threshold}%  
        **Memory Threshold:** {st.session_state.memory_threshold}%  
        **Disk Threshold:** {st.session_state.disk_threshold}%
        """)
        
    elif page == "About":
        st.title("ℹ️ About")
        st.write("This is a final project for Data Center Monitoring System course.")
        st.write("It integrates data logging, real-time dashboarding, alerting, and reporting.")
        st.write("本專案為「資料中心監控系統」課程之期末專題。")
        st.write("本系統整合了資料記錄、即時儀表板、告警系統以及報表生成功能。")

    conn.close()

# --- Main Execution ---
if not st.session_state.logged_in:
    show_login()
else:
    main_app()