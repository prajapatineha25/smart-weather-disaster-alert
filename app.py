
import streamlit as st
import requests
import pandas as pd
import plotly.express as px


# PAGE CONFIGURATION

st.set_page_config(
    page_title="Smart Weather & Disaster Alert",
    page_icon="🌦️",
    layout="wide"
)


# PROFESSIONAL BLUE DASHBOARD DESIGN

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

.stApp {
    background:
    radial-gradient(circle at 8% 0%, rgba(59,130,246,.22), transparent 28%),
    radial-gradient(circle at 95% 10%, rgba(14,165,233,.16), transparent 25%),
    linear-gradient(135deg,#071426 0%,#0b1e35 48%,#102b49 100%);
    color: #eef6ff;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2.5rem;
}

h1, h2, h3, p, label, .stMarkdown {
    color: #eef6ff;
}

.hero {
    padding: 30px 34px;
    border: 1px solid rgba(148,190,230,.22);
    border-radius: 24px;
    background: linear-gradient(
        120deg,
        rgba(30,91,153,.52),
        rgba(14,37,66,.78)
    );
    box-shadow: 0 18px 50px rgba(0,0,0,.22);
    margin-bottom: 24px;
}

.kicker {
    color: #8fd3ff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero h1 {
    color: white;
    font-size: clamp(28px,4vw,42px);
    font-weight: 800;
    margin: 8px 0;
}

.hero p {
    color: #c7def5;
    font-size: 15px;
    margin: 0;
}

.section-title {
    font-size: 21px;
    font-weight: 750;
    color: #f4f9ff;
    margin: 22px 0 12px;
}

.info-card {
    background: linear-gradient(
        145deg,
        rgba(25,57,91,.92),
        rgba(13,36,63,.94)
    );
    border: 1px solid rgba(148,190,230,.18);
    border-radius: 18px;
    padding: 18px 20px;
    min-height: 110px;
}

.card-label {
    color: #a9c8e7;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 9px;
}

.card-value {
    color: white;
    font-size: 26px;
    font-weight: 800;
    line-height: 1.2;
}

.card-note {
    color: #8fb6d9;
    font-size: 12px;
    margin-top: 7px;
}

div[data-testid="stTextInput"] input {
    background: #102a46;
    color: white;
    border: 1px solid #42698e;
    border-radius: 12px;
}

div[data-testid="stButton"] button {
    border-radius: 12px;
    border: 0;
    font-weight: 700;
    min-height: 43px;
    background: linear-gradient(90deg,#1687e8,#16a8d8);
    color: white;
}

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(148,190,230,.2);
    border-radius: 14px;
    overflow: hidden;
}

div[data-testid="stAlert"],
div[data-testid="stExpander"] {
    border-radius: 14px;
}

div[data-testid="stExpander"] {
    background: rgba(20,48,78,.72);
    border: 1px solid rgba(148,190,230,.2);
}

div[data-testid="stMetric"] {
    background: rgba(20,48,78,.72);
    border: 1px solid rgba(148,190,230,.2);
    border-radius: 16px;
    padding: 14px 16px;
}

div[data-testid="stMetricLabel"] {
    color: #b8d2eb;
}

div[data-testid="stMetricValue"] {
    color: white;
}

.footer {
    text-align: center;
    color: #83a9cc;
    font-size: 12px;
    padding: 22px 0 4px;
}
</style>
""", unsafe_allow_html=True)


# WEATHER DESCRIPTION

def weather_description(code):

    codes = {
        0: "Clear Sky ☀️",
        1: "Mainly Clear 🌤️",
        2: "Partly Cloudy ⛅",
        3: "Overcast ☁️",
        45: "Fog 🌫️",
        48: "Fog 🌫️",
        51: "Light Drizzle 🌦️",
        53: "Moderate Drizzle 🌦️",
        55: "Heavy Drizzle 🌧️",
        61: "Light Rain 🌧️",
        63: "Moderate Rain 🌧️",
        65: "Heavy Rain 🌧️",
        71: "Light Snow ❄️",
        73: "Moderate Snow ❄️",
        75: "Heavy Snow ❄️",
        80: "Rain Showers 🌦️",
        81: "Moderate Rain Showers 🌧️",
        82: "Heavy Rain Showers ⛈️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with Hail ⛈️",
        99: "Heavy Thunderstorm ⛈️"
    }

    return codes.get(code, "Unknown Weather")



# GET WEATHER DATA

@st.cache_data(ttl=600)
def get_weather(city):

    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=20
        )

        if geo.status_code == 429:
            return None, "Weather API is busy. Please try again later."

        geo.raise_for_status()

        results = geo.json().get("results")

        if not results:
            return None, "City not found. Please enter a valid city."

        location = results[0]

        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "rain,"
                    "wind_speed_10m,"
                    "weather_code"
                ),
                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_probability_max,"
                    "precipitation_sum,"
                    "wind_speed_10m_max,"
                    "wind_gusts_10m_max"
                ),
                "forecast_days": 7,
                "timezone": "auto"
            },
            timeout=20
        )

        if response.status_code == 429:
            return None, "Weather API is busy. Please try again later."

        response.raise_for_status()

        result = response.json()

        return {
            "location": location,
            "current": result["current"],
            "daily": result["daily"],
            "units": result["current_units"],
            "daily_units": result["daily_units"]
        }, None

    except requests.exceptions.RequestException as e:
        return None, f"Weather API connection error: {e}"

# WEATHER RISK ANALYSIS

def analyze_weather(current, daily):

    alerts = []
    risk_level = "No Major Risk"

    def add_alert(level, title, message):

        nonlocal risk_level

        alerts.append((level, title, message))

        if level == "High Risk":
            risk_level = "High Risk"

        elif level == "Moderate Risk" and risk_level == "No Major Risk":
            risk_level = "Moderate Risk"

    # CURRENT WEATHER CONDITIONS

    temperature = current["temperature_2m"]
    wind = current["wind_speed_10m"]
    rain = current["rain"]
    weather_code = current["weather_code"]

    if temperature >= 40:

        add_alert(
            "High Risk",
            "Extreme Temperature Alert 🌡️",
            "Temperature is very high. Stay hydrated and follow local advisories."
        )

    elif temperature >= 35:

        add_alert(
            "Moderate Risk",
            "High Temperature Indicator 🌡️",
            "Temperature is high. Avoid prolonged outdoor exposure."
        )

    if wind >= 50:

        add_alert(
            "High Risk",
            "High Wind Alert 🌬️",
            "Strong winds detected. Follow local weather advisories."
        )

    elif wind >= 30:

        add_alert(
            "Moderate Risk",
            "Moderate Wind Indicator 🌬️",
            "Moderate strong winds detected. Be careful outdoors."
        )

    if rain >= 7.5:

        add_alert(
            "High Risk",
            "Heavy Rain Indicator 🌧️",
            "Heavy rainfall indicator detected. Check local weather updates."
        )

    elif rain >= 2.5:

        add_alert(
            "Moderate Risk",
            "Rain Indicator 🌧️",
            "Rainfall is detected. Check weather conditions before travelling."
        )

    if weather_code in [95, 96, 99]:

        add_alert(
            "High Risk",
            "Thunderstorm Alert ⛈️",
            "Thunderstorm conditions are reported. Follow official alerts."
        )

    # 7-DAY WEATHER FORECAST

    for i, date in enumerate(daily["time"]):

        forecast_rain = daily["precipitation_probability_max"][i]
        forecast_temperature = daily["temperature_2m_max"][i]
        forecast_wind = daily["wind_speed_10m_max"][i]
        forecast_gust = daily["wind_gusts_10m_max"][i]
        forecast_code = daily["weather_code"][i]

        if forecast_rain is not None:

            if forecast_rain >= 70:

                add_alert(
                    "High Risk",
                    f"High Rain Risk Forecast - {date} 🌧️",
                    f"Rain probability is {forecast_rain}%. Check local weather updates."
                )

            elif forecast_rain >= 40:

                add_alert(
                    "Moderate Risk",
                    f"Moderate Rain Forecast - {date} 🌧️",
                    f"Rain probability is {forecast_rain}%. Monitor weather updates."
                )

        if forecast_temperature is not None:

            if forecast_temperature >= 40:

                add_alert(
                    "High Risk",
                    f"High Temperature Forecast - {date} 🌡️",
                    f"Maximum temperature may reach {forecast_temperature}°C."
                )

            elif forecast_temperature >= 35:

                add_alert(
                    "Moderate Risk",
                    f"Temperature Indicator - {date} 🌡️",
                    f"Maximum temperature may reach {forecast_temperature}°C."
                )

        if forecast_wind is not None:

            if forecast_wind >= 50:

                add_alert(
                    "High Risk",
                    f"High Wind Forecast - {date} 🌬️",
                    f"Maximum wind speed may reach {forecast_wind} km/h."
                )

            elif forecast_wind >= 30:

                add_alert(
                    "Moderate Risk",
                    f"Wind Indicator - {date} 🌬️",
                    f"Maximum wind speed may reach {forecast_wind} km/h."
                )

        if forecast_gust is not None:

            if forecast_gust >= 70:

                add_alert(
                    "High Risk",
                    f"Strong Wind Gust Forecast - {date} 🌬️",
                    f"Wind gusts may reach {forecast_gust} km/h."
                )

            elif forecast_gust >= 50:

                add_alert(
                    "Moderate Risk",
                    f"Wind Gust Indicator - {date} 🌬️",
                    f"Wind gusts may reach {forecast_gust} km/h."
                )

        if forecast_code in [95, 96, 99]:

            add_alert(
                "High Risk",
                f"Thunderstorm Forecast - {date} ⛈️",
                "Thunderstorm conditions are forecast. Follow official advisories."
            )

    return risk_level, alerts


# MAIN DASHBOARD HEADER

st.markdown("""
<div class="hero">
    <div class="kicker">LIVE WEATHER INTELLIGENCE</div>
    <h1>🌤️ Smart Weather &amp; Disaster Alert</h1>
    <p>
        Live weather monitoring and 7-day forecast.
    </p>
</div>
""", unsafe_allow_html=True)


# CITY SEARCH

st.markdown(
    '<div class="section-title">📍 Explore weather by location</div>',
    unsafe_allow_html=True
)

left, right = st.columns([4, 1])

with left:

    city = st.text_input(
        "Enter city name",
        value=st.session_state.get("last_city", ""),
        placeholder="For example: Ahmedabad"
    )

with right:

    st.write("")
    st.write("")

    clicked = st.button(
        "🔍 Check Weather",
        type="primary",
        use_container_width=True
    )


if clicked:

    if not city.strip():

        st.warning("Please enter a city name.")

    else:

        try:

            with st.spinner("Getting the latest available weather data..."):

                result, error = get_weather(city.strip())

            if error:

                st.error(error)

            else:

                st.session_state["weather_data"] = result
                st.session_state["last_city"] = city.strip()

        except requests.exceptions.RequestException as exc:

            st.error(f"Weather API connection error: {exc}")

        except (KeyError, ValueError, TypeError) as exc:

            st.error(f"Weather data processing error: {exc}")


# DISPLAY WEATHER DATA

data = st.session_state.get("weather_data")

if data:

    location = data["location"]
    current = data["current"]
    daily = data["daily"]
    units = data["units"]

    st.markdown(
        f'<div class="section-title">'
        f'Weather overview · {location["name"]}, '
        f'{location.get("country", "")}</div>',
        unsafe_allow_html=True
    )

    # CURRENT CONDITIONS

    st.markdown(
        f'<div class="info-card">'
        f'<div class="card-label">CURRENT CONDITIONS</div>'
        f'<div class="card-value">'
        f'{weather_description(current["weather_code"])}'
        f'</div>'
        f'<div class="card-note">'
        f'Latest available observation for this location'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # WEATHER METRICS

    cols = st.columns(3)

    cols[0].metric(
        "🌡️ Temperature",
        f'{current["temperature_2m"]} {units["temperature_2m"]}'
    )

    cols[1].metric(
        "💧 Humidity",
        f'{current["relative_humidity_2m"]}%'
    )

    cols[2].metric(
        "🌬️ Wind Speed",
        f'{current["wind_speed_10m"]} {units["wind_speed_10m"]}'
    )

    cols = st.columns(3)

    cols[0].metric(
        "🌡️ Feels Like",
        f'{current["apparent_temperature"]} {units["apparent_temperature"]}'
    )

    cols[1].metric(
        "🌧️ Rain",
        f'{current["rain"]} {units["rain"]}'
    )

    cols[2].metric(
        "☔ Precipitation",
        f'{current["precipitation"]} {units["precipitation"]}'
    )

    # 7 DAYS FORECAST

    st.markdown(
        '<div class="section-title">📅 7-Day Weather Forecast</div>',
        unsafe_allow_html=True
    )

    forecast_df = pd.DataFrame({

        "Date": daily["time"],

        "Weather": [
            weather_description(code)
            for code in daily["weather_code"]
        ],

        "Max Temp (°C)": daily["temperature_2m_max"],

        "Min Temp (°C)": daily["temperature_2m_min"],

        "Rain Chance (%)": daily["precipitation_probability_max"],

        "Max Wind (km/h)": daily["wind_speed_10m_max"]

    })

    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )

    # TEMPERATURE GRAPH

    st.markdown(
        '<div class="section-title">📈 Weekly Temperature Trend</div>',
        unsafe_allow_html=True
    )

    graph_df = pd.DataFrame({

        "Date": daily["time"],

        "Maximum Temperature": daily["temperature_2m_max"],

        "Minimum Temperature": daily["temperature_2m_min"]

    })

    fig = px.line(
        graph_df,
        x="Date",
        y=[
            "Maximum Temperature",
            "Minimum Temperature"
        ],
        markers=True,
        title="7-Day Temperature Forecast"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(12,32,54,.55)",
        font=dict(color="#eaf4ff"),
        legend_title_text="",
        margin=dict(l=10, r=10, t=55, b=10),
        xaxis_title="Date",
        yaxis_title="Temperature (°C)"
    )

    fig.update_traces(
        line=dict(width=3)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # FINAL WEATHER STATUS MESSAGE

    risk_level, alerts = analyze_weather(current, daily)

    if risk_level == "High Risk":

        st.error(
            "🚨 HIGH WEATHER RISK DETECTED! "
            "One or more high-risk weather indicators were detected. "
            "Please follow official weather advisories."
        )

    elif risk_level == "Moderate Risk":

        st.warning(
            "⚠️ MODERATE WEATHER RISK DETECTED! "
            "Some moderate weather indicators were detected. "
            "Please monitor weather updates and take precautions."
        )

    else:

        st.success(
            "🌤️ GOOD NEWS! "
            "No major weather risk indicators were detected "
            "in the available 7-day forecast. "
            "Have a wonderful day!"
        )

    # DISPLAY ALL WEATHER ALERTS

    if alerts:

        st.markdown(
            '<div class="section-title">⚠️ Weather Risk Alerts</div>',
            unsafe_allow_html=True
        )

        for level, title, message in alerts:

            if level == "High Risk":

                st.error(f"🚨 {title}: {message}")

            else:

                st.warning(f"⚠️ {title}: {message}")




# WELCOME MESSAGE

else:

    st.markdown("""
    <div class="info-card">
        <div class="card-label">WELCOME</div>
        <div class="card-value">
            Your Weather Dashboard Starts Here
        </div>
        <div class="card-note">
            Enter a city above and select Check Weather
            to view current conditions and forecast.
        </div>
    </div>
    """, unsafe_allow_html=True)


# FOOTER

st.markdown("""
<div class="footer">
    Smart Weather & Disaster Alert System
    <br>
    Thanks For Visiting 🙂
</div>
""", unsafe_allow_html=True)
