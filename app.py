import streamlit as st
import requests
from pyairtable import Api
from datetime import datetime
import base64
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Hettie's Secret Surf Spots",
    page_icon="🏄‍♀️",
    layout="centered"
)

def get_base64_image(image_path):
    """Convert image to base64 for embedding in HTML."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# Get cartoon as base64
cartoon_base64 = get_base64_image("Cartoon.png")

# Custom CSS for beachy, kid-friendly styling
st.markdown(f"""
<style>
    /* Main background */
    .stApp {{
        background-color: #F5F0E8;
    }}

    /* Hero header section */
    .hero-header {{
        text-align: center;
        padding: 1rem 1rem 0.5rem 1rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }}

    .title-top {{
        font-size: 4rem;
        font-weight: 800;
        color: #3A3A3A;
        margin: 0;
        line-height: 1.1;
        letter-spacing: -1px;
        text-transform: uppercase;
        text-align: center;
        width: 100%;
    }}

    .title-bottom {{
        font-size: 2.5rem;
        font-weight: 700;
        color: #3A3A3A;
        margin: 0;
        line-height: 1.2;
        letter-spacing: 2px;
        text-transform: uppercase;
        text-align: center;
        width: 100%;
    }}

    .cartoon-inline {{
        height: 200px;
        width: auto;
        mix-blend-mode: multiply;
        margin: 1rem auto;
        display: block;
    }}

    .slogan {{
        font-family: 'Georgia', 'Times New Roman', cursive, serif;
        font-style: italic;
        font-size: 1.2rem;
        color: #5A5A5A;
        text-align: center;
        margin-top: 2rem;
        padding: 1rem;
        border-top: 1px solid #D0D0D0;
    }}

    /* Wind box */
    .wind-box {{
        background-color: #C5D1C5;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }}

    .wind-title {{
        font-size: 1.2rem;
        font-weight: bold;
        color: #3A3A3A;
        margin-bottom: 0.5rem;
    }}

    .wind-info {{
        font-size: 1.1rem;
        color: #3A3A3A;
    }}

    /* Section headers */
    .section-header-great {{
        background-color: #B8D4B8;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin: 1rem 0 0.5rem 0;
        font-size: 1.3rem;
        font-weight: bold;
        color: #2D5A2D;
    }}

    .section-header-marginal {{
        background-color: #E8DCC8;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin: 1rem 0 0.5rem 0;
        font-size: 1.3rem;
        font-weight: bold;
        color: #6B5B3D;
    }}

    .section-header-nogo {{
        background-color: #E0C8C8;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin: 1rem 0 0.5rem 0;
        font-size: 1.3rem;
        font-weight: bold;
        color: #6B3D3D;
    }}

    /* Spot cards */
    .spot-card {{
        background-color: white;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin: 0.3rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        font-size: 1.1rem;
        color: #3A3A3A;
    }}

    /* Location text */
    .location-text {{
        font-size: 0.9rem;
        color: #666;
        text-align: center;
    }}

    /* Hide Streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
</style>
""", unsafe_allow_html=True)


def get_wind_direction_name(degrees):
    """Convert wind degrees to compass direction."""
    directions = [
        "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"
    ]
    index = round(degrees / 22.5) % 16
    return directions[index]


def fetch_wind_data():
    """Fetch current wind data from Open-Meteo API for Forster, NSW."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": -32.18,
        "longitude": 152.52,
        "current": "wind_speed_10m,wind_direction_10m",
        "timezone": "Australia/Sydney"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        return {
            "direction": data["current"]["wind_direction_10m"],
            "speed": data["current"]["wind_speed_10m"],
            "time": data["current"]["time"]
        }
    except Exception as e:
        st.error(f"Could not fetch wind data: {e}")
        return None


def fetch_spots():
    """Fetch surf spots from Airtable."""
    try:
        # Try to get API key from Streamlit secrets (for deployment)
        # or environment variable (for local testing)
        api_key = st.secrets.get("AIRTABLE_API_KEY", None)

        if not api_key:
            st.error("Airtable API key not found. Please set AIRTABLE_API_KEY in secrets.")
            return []

        api = Api(api_key)
        table = api.table("appkndd5MsvbRFpSX", "tblycmm741zZVTlrr")
        records = table.all()

        spots = []
        for record in records:
            fields = record["fields"]
            spots.append({
                "name": fields.get("Name", "Unknown"),
                "Great_Min_deg": fields.get("Great_Min_deg", 0),
                "Great_Max_deg": fields.get("Great_Max_deg", 0),
                "Marginal_Min_deg": fields.get("Marginal_Min_deg", 0),
                "Marginal_Max_deg": fields.get("Marginal_Max_deg", 0),
                "Marginal_Min_Alt_deg": fields.get("Marginal_Min_Alt_deg", 0),
                "Marginal_Max_Alt_deg": fields.get("Marginal_Max_Alt_deg", 0),
                "NoGo_Min_deg": fields.get("NoGo_Min_deg", 0),
                "NoGo_Max_deg": fields.get("NoGo_Max_deg", 0),
            })

        return spots
    except Exception as e:
        st.error(f"Could not fetch spots from Airtable: {e}")
        return []


def is_in_range(angle, min_deg, max_deg):
    """Check if angle is within range, handling compass wrap-around."""
    if min_deg is None or max_deg is None:
        return False

    if min_deg <= max_deg:
        return min_deg <= angle <= max_deg
    else:
        # Wraps around 360° (e.g., 350° to 30°)
        return angle >= min_deg or angle <= max_deg


def classify_spot(wind_deg, spot):
    """Classify a spot based on current wind direction."""
    # Check Great range
    if is_in_range(wind_deg, spot["Great_Min_deg"], spot["Great_Max_deg"]):
        return "great"

    # Check Marginal ranges (primary + alt)
    if is_in_range(wind_deg, spot["Marginal_Min_deg"], spot["Marginal_Max_deg"]):
        return "marginal"
    if is_in_range(wind_deg, spot["Marginal_Min_Alt_deg"], spot["Marginal_Max_Alt_deg"]):
        return "marginal"

    return "nogo"


def main():
    # Hero header with cartoon integrated into title
    st.markdown(f'''
    <div class="hero-header">
        <div class="title-top">Hettie's Secret</div>
        <img src="data:image/png;base64,{cartoon_base64}" class="cartoon-inline" alt="Hettie">
        <div class="title-bottom">Surf Spots</div>
    </div>
    ''', unsafe_allow_html=True)

    # Fetch data
    wind_data = fetch_wind_data()
    spots = fetch_spots()

    if wind_data:
        # Wind info box
        direction_name = get_wind_direction_name(wind_data["direction"])

        # Parse and format the time
        try:
            time_obj = datetime.fromisoformat(wind_data["time"].replace("Z", "+00:00"))
            formatted_time = time_obj.strftime("%I:%M %p")
        except:
            formatted_time = wind_data["time"]

        st.markdown(f"""
        <div class="wind-box">
            <div class="wind-title">CURRENT WIND</div>
            <div class="wind-info">
                <strong>{direction_name}</strong> ({wind_data["direction"]}°) at <strong>{wind_data["speed"]} km/h</strong>
            </div>
            <div class="location-text">Forster, NSW • Updated: {formatted_time}</div>
        </div>
        """, unsafe_allow_html=True)

        # Refresh button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()

        if spots:
            # Classify all spots
            great_spots = []
            marginal_spots = []
            nogo_spots = []

            for spot in spots:
                classification = classify_spot(wind_data["direction"], spot)
                if classification == "great":
                    great_spots.append(spot["name"])
                elif classification == "marginal":
                    marginal_spots.append(spot["name"])
                else:
                    nogo_spots.append(spot["name"])

            # Display Great spots
            if great_spots:
                st.markdown('<div class="section-header-great">🤙 GO GO GO!</div>', unsafe_allow_html=True)
                for spot_name in sorted(great_spots):
                    st.markdown(f'<div class="spot-card">{spot_name}</div>', unsafe_allow_html=True)

            # Display Marginal spots
            if marginal_spots:
                st.markdown('<div class="section-header-marginal">🤔 MAYBE...</div>', unsafe_allow_html=True)
                for spot_name in sorted(marginal_spots):
                    st.markdown(f'<div class="spot-card">{spot_name}</div>', unsafe_allow_html=True)

            # Display No-go spots
            if nogo_spots:
                st.markdown('<div class="section-header-nogo">😬 NOT TODAY!</div>', unsafe_allow_html=True)
                for spot_name in sorted(nogo_spots):
                    st.markdown(f'<div class="spot-card">{spot_name}</div>', unsafe_allow_html=True)
    else:
        st.warning("Unable to load wind data. Please try refreshing the page.")

    # Slogan at the bottom
    st.markdown('''
    <div class="slogan">
        "Make sure to meet the sandman and bring back some evidence!"
    </div>
    ''', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
