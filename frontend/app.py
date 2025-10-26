# frontend/app.py
import streamlit as st
import requests
import pandas as pd
import os 
import base64

# ---------- Page configuration ----------
st.set_page_config(page_title="Mental Wellness Tracker", layout="centered")



st.title("Mental Wellness Tracker with Trends")
st.write("Track your mood, stress, sleep, and see wellness trends over time!")

# ---------- User Inputs ----------
journal = st.text_area("Write your mood/journal for today:", height=150)
stress = st.slider("Stress level (1–10):", 1, 10, 5)
sleep_options = [i/2 for i in range(4, 19)]  # 2.0, 2.5, ..., 9.0

sleep = st.selectbox(
    "Sleep hours last night:", 
    options=sleep_options, 
    format_func=lambda x: f"{x} hrs"
)

if st.button("Check Wellness"):
    try:
        params = {"journal": journal, "stress": stress, "sleep": sleep}
        response = requests.get("http://127.0.0.1:8000/wellness", params=params)

        if response.status_code == 200:
            data = response.json()

            # Display results
            st.metric("Wellness Score", f"{data['wellness_score']}/100")
            st.info(data["advice"])
            st.write(f"Sentiment Score: {data['sentiment']:.2f}")

            # Emoji based on sentiment
            if data['sentiment'] > 0.3:
                st.write("😊 Positive Mood")
            elif data['sentiment'] < -0.3:
                st.write("😟 Negative Mood")
            else:
                st.write("😐 Neutral Mood")

            # Display wellness trend chart
            log_file = "../backend/wellness_logs.csv"
            if os.path.exists(log_file):
                df = pd.read_csv(log_file)
                df['date'] = pd.to_datetime(df['date'])
                st.subheader("📈 Wellness Trend Over Time")
                st.line_chart(df.set_index('date')['wellness_score'])

        else:
            st.error("Failed to get response from API. Is backend running?")

    except Exception as e:
        st.error(f"Error: {e}")
