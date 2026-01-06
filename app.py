import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from analysis import analyze_city
from weather import get_weather

st.title("Температурный анализ и мониторинг")

file = st.file_uploader("Загрузите temperature_data.csv", type="csv")
if not file:
    st.stop()

df = pd.read_csv(file, parse_dates=["timestamp"])

city = st.selectbox("Город", df["city"].unique())
city_df, season_stats = analyze_city(df, city)

st.subheader("Описательная статистика")
st.dataframe(city_df["temperature"].describe())

fig = px.line(city_df, x="timestamp", y="temperature", title="Температура во времени")
anomalies = city_df[city_df["anomaly"]]
fig.add_scatter(x=anomalies["timestamp"], y=anomalies["temperature"], mode="markers", name="Аномалии")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Сезонные показатели")
st.dataframe(season_stats)

st.subheader("Текущая температура")
st.info(
    "Чтобы получить данные о текущей температуре, "
    "введите свой OpenWeatherMap API Key.\n\n"
    "Можно нажать Enter или кнопку 'Подтвердить'."
)

if "api_submitted" not in st.session_state:
    st.session_state.api_submitted = False

api_key_input = st.text_input("OpenWeatherMap API Key", type="password")
submit_button = st.button("Подтвердить")

if api_key_input and (submit_button or st.session_state.api_submitted):
    st.session_state.api_submitted = True
    api_key = api_key_input

    data = get_weather(city, api_key)

    if data.get("cod") == 401:
        st.error(data["message"])
    elif data.get("cod") != 200:
        st.error("Не удалось получить данные о погоде")
    else:
        temp = data["main"]["temp"]

        month = datetime.now().month
        season_map = {
            12: "winter", 1: "winter", 2: "winter",
            3: "spring", 4: "spring", 5: "spring",
            6: "summer", 7: "summer", 8: "summer",
            9: "autumn", 10: "autumn", 11: "autumn"
        }
        season = season_map[month]

        season_row = season_stats[season_stats["season"] == season].iloc[0]
        season_diff = temp - season_row["mean"]
        if abs(season_row["mean"]) > 1.0:
            season_percent = 100 * season_diff / season_row["mean"]
            season_delta = f"{season_diff:+.1f}°C ({season_percent:+.1f}%)"
        else:
            season_delta = f"{season_diff:+.1f}°C"

        st.metric(f"Сезон ({season})", f"{temp:.1f} °C", delta=season_delta)