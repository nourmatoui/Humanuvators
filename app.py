import streamlit as st
import requests
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Tunis EMS - Humanovators", layout="wide")

st.title("🚑 Smart EMS Dispatch: Tunis")
st.markdown("---")

with st.sidebar:
    st.header("Emergency Details")

    lat = st.number_input("Latitude",  value=36.8093, format="%.4f")
    lon = st.number_input("Longitude", value=10.1345, format="%.4f")

    criticality = st.select_slider(
        "Criticality Level",
        options=[1, 2, 3, 4, 5],
        help="1: Stable | 5: Life-Threatening"
    )

    st.info(f"Current Location: ({lat}, {lon})")

    if st.button("🚨 SEND SOS", use_container_width=True, type="primary"):
        payload = {
            "citizen_lat": lat,
            "citizen_lon": lon,
            "criticality": criticality
        }

        with st.spinner("Optimizing Hospital & Route..."):
            try:
                response = requests.post("http://127.0.0.1:8000/dispatch", json=payload)
                if response.status_code == 200:
                    st.session_state['data'] = response.json()
                    st.session_state['lat']  = lat
                    st.session_state['lon']  = lon
                    st.success("Ambulance Dispatched!")
                else:
                    st.error(f"Backend error: {response.text}")
            except Exception as e:
                st.error(f"Cannot connect to backend: {e}")

if 'data' in st.session_state:
    res     = st.session_state['data']
    cit_lat = st.session_state['lat']
    cit_lon = st.session_state['lon']

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Dispatch Decision")
        st.metric("Target Hospital", res['hospital'])
        st.metric("Estimated Arrival", f"{res['eta_mins']} mins")

        st.write("**Hospital Rankings:**")
        for h in res.get('rankings', []):
            st.write(f"- **{h['name']}** | Score: {h['score']} | ETA: {h['eta_mins']} min")

        st.write("---")
        st.write("**System Justification:**")
        st.write("Selected based on specialized care availability, ER occupancy, and road safety metrics.")

    with col2:
        st.subheader("Live Route Map")
        m = folium.Map(location=[cit_lat, cit_lon], zoom_start=13)

        folium.PolyLine(res['route'], color="red", weight=5, opacity=0.8,
                        tooltip="EMS Route").add_to(m)

        folium.Marker(
            [cit_lat, cit_lon],
            popup="Incident Location",
            icon=folium.Icon(color='green')
        ).add_to(m)

        folium.Marker(
            res['route'][-1],
            popup=f"🏥 {res['hospital']}",
            icon=folium.Icon(color='red')
        ).add_to(m)

        st_folium(m, width=700, height=500)

else:
    st.info("Awaiting Emergency Trigger. Please set your location, select criticality, and press SOS.")