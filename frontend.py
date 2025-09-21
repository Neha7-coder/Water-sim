import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="💧 WaterSim Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for clean modern look
st.markdown("""
<style>
body {
    background-color: #f0f2f6;
    color: #333;
}
h1, h2, h3 {
    font-family: 'Arial', sans-serif;
}
div[data-testid="stMetricValue"] {
    font-size: 28px !important;
    font-weight: bold !important;
}
</style>
""", unsafe_allow_html=True)

st.title("💧 WaterSim Smart Dashboard")
st.markdown("---")

# Containers
tank_container = st.empty()
info_container = st.empty()
metrics_container = st.empty()
chart_container = st.empty()
history_container = st.empty()

# --- Button to generate a new reading ---
if st.button("🔄 Generate New Reading", key="refresh"):
    try:
        # Fetch new reading
        response = requests.get("http://127.0.0.1:5000/data")
        data = response.json()

        water_level = data.get("water_level")
        capacity = data.get("capacity")
        percent = data.get("percent")
        status = data.get("status")
        alert = data.get("alert")
        inflow = data.get("inflow")
        outflow = data.get("outflow")
        temperature = data.get("temperature")

        # Display main metric
        st.metric("💧 Water Level", f"{water_level} / {capacity} L")
        st.metric("🌡 Temperature", f"{temperature} °C")

        # --- Tank visualization ---
        if status == "Overflow":
            color = "#FF4B4B"
        elif status == "Low":
            color = "#FFA500"
        elif status == "Leakage":
            color = "#FFD700"
        else:
            if percent > 70:
                color = "#FF4B4B"
            elif percent > 40:
                color = "#FFD700"
            else:
                color = "#00BFFF"

        tank_html = f"""
        <div style="border:3px solid #555; width:220px; height:360px; position: relative; 
                    background-color:#e0e0e0; border-radius:15px; margin:auto; box-shadow: 3px 3px 15px #aaa;">
            <div style="position:absolute; bottom:0; width:100%; height:{percent}%; 
                        background: linear-gradient(to top, {color}, #0077b3); border-radius:15px; transition: height 0.5s;"></div>
            <div style="position:absolute; top:0; width:100%; text-align:center; font-weight:bold; color:#333;
                        font-size:22px; padding-top:5px;">{water_level}/{capacity} L</div>
        </div>
        """
        tank_container.markdown(tank_html, unsafe_allow_html=True)

        # --- Alerts ---
        if alert:
            info_container.markdown(f"<h3 style='color:red'>{alert}</h3>", unsafe_allow_html=True)
        else:
            info_container.success(f"Inflow: {inflow} L, Outflow: {outflow} L. Status: {status} ✅")

        # --- Fetch history ---
        history_response = requests.get("http://127.0.0.1:5000/history")
        history_data = history_response.json()
        if history_data:
            df = pd.DataFrame(history_data[-10:])[["timestamp", "water_level", "percent", "status", "inflow", "outflow", "temperature", "alert"]]

            # --- Table ---
            history_container.markdown("### 📜 Last 10 Readings")
            history_container.table(df)

            # --- Line chart ---
            fig = px.line(df, x="timestamp", y="water_level", markers=True,
                          title="📈 Water Level Over Time",
                          labels={"water_level":"Water Level (L)", "timestamp":"Timestamp"},
                          line_shape="spline")
            fig.update_layout(height=350, margin=dict(l=20,r=20,t=40,b=20), plot_bgcolor="#f0f2f6")
            chart_container.plotly_chart(fig, use_container_width=True)

            # --- Metrics ---
            avg_level = round(df["water_level"].mean(),2)
            total_inflow = df["inflow"].sum()
            total_outflow = df["outflow"].sum()
            metrics_container.markdown("### 📊 Summary Metrics")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Avg Water Level", f"{avg_level} L")
            col2.metric("Total Inflow", f"{total_inflow} L")
            col3.metric("Total Outflow", f"{total_outflow} L")
            col4.metric("Current Temp", f"{temperature} °C")

    except Exception as e:
        st.error(f"Failed to fetch data: {e}")

# --- Sidebar ---
with st.sidebar:
    st.header("WaterSim Info & Tips")
    st.markdown("""
    - 💧 Simulates a smart water tank
    - 🚨 Alerts: Overflow, Low Water, Sudden Drop
    - 🔄 Click 'Generate New Reading' to simulate a new reading
    - 📊 Last 10 readings and interactive line chart displayed
    - Metrics show average water level, total inflow/outflow, temperature
    - 🌟 Refresh whenever you want a new reading
    """)
