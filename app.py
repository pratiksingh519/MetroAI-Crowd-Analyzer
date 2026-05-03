import streamlit as st
import pandas as pd
import pydeck as pdk
from model import predict

st.set_page_config(page_title="AI Transport System", layout="wide")

# 🎨 Styling
st.markdown("""
<style>
.main {background-color: #0E1117; color: white;}
div.stButton > button {
    background-color: #FF4B4B;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

st.title("🚇 AI Transport Crowd Prediction System")

stations = {
    "Rajiv Chowk": [28.6330, 77.2194],
    "Kashmere Gate": [28.6675, 77.2273],
    "Hauz Khas": [28.5494, 77.2001],
    "Noida City Centre": [28.5745, 77.3560],
    "Botanical Garden": [28.5630, 77.3340],
    "Vaishali": [28.6495, 77.3391],
    "Anand Vihar": [28.6469, 77.3155],
    "Dwarka Sector 21": [28.5510, 77.0560]
}

days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

# Inputs
col1, col2, col3 = st.columns(3)

with col1:
    station = st.selectbox("📍 Station", list(stations.keys()))

with col2:
    day = st.selectbox("📅 Day", days)

with col3:
    hour = st.slider("⏰ Hour", 0, 23, 9)

col4, col5, col6 = st.columns(3)

with col4:
    temp = st.slider("🌡️ Temperature", 10, 45, 30)

with col5:
    rain = st.selectbox("🌧️ Rain", ["No", "Yes"])

with col6:
    holiday = st.selectbox("🎉 Holiday", ["No", "Yes"])

# Predict
if st.button("🔮 Predict Crowd"):

    result = predict(station, hour, day, temp, rain, holiday)

    # 🔥 IMPORTANT: dict से values निकालो
    crowd = result["crowd"]
    suggestion = result["suggestion"]
    time_category = result["time_category"]

    # Dashboard Cards
    colA, colB, colC = st.columns(3)

    colA.metric("👥 Crowd", crowd)   # ✔ सही

    if crowd == 0:
        colB.metric("Status", "Closed 🚫")
    elif crowd > 200000:
        colB.metric("Status", "High 🚨")
    elif crowd > 80000:
        colB.metric("Status", "Medium ⚠️")
    else:
        colB.metric("Status", "Low ✅")

    colC.metric("📍 Station", station)

    # Message
    st.info(f"💡 {suggestion} ({time_category})")

    # 🔥 Heatmap
    map_data = []
    for s, coord in stations.items():
        res = predict(s, hour, day, temp, rain, holiday)
        c = res["crowd"]

        if c > 200000:
            color = [255, 0, 0]
        elif c > 80000:
            color = [255, 165, 0]
        else:
            color = [0, 200, 0]

        map_data.append({"lat": coord[0], "lon": coord[1], "color": color})

    df_map = pd.DataFrame(map_data)

    st.subheader("🗺️ Crowd Heatmap")

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df_map,
        get_position='[lon, lat]',
        get_color='color',
        get_radius=500
    )

    view = pdk.ViewState(latitude=28.63, longitude=77.22, zoom=10)
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view))

    # 🔥 Graph
    st.subheader("📊 Crowd Trend")

    hours = list(range(6, 23))
    preds = [predict(station, h, day, temp, rain, holiday)["crowd"] for h in hours]

    chart = pd.DataFrame({"Hour": hours, "Crowd": preds})
    st.line_chart(chart.set_index("Hour"))

    # 🔥 Best suggestion
    st.subheader("🧠 Best Time Suggestion")

    best_day, best_hour, min_val = None, None, float("inf")

    for d in days:
        for h in range(6, 23):
            val = predict(station, h, d, temp, rain, holiday)["crowd"]
            if val < min_val:
                min_val = val
                best_day = d
                best_hour = h

    st.success(f"🚀 Best time: {best_day} at {best_hour}:00 hrs")