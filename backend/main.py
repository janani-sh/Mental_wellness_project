# backend/main.py
from fastapi import FastAPI
from textblob import TextBlob
import pandas as pd
from datetime import datetime
import os

app = FastAPI(title="AI Mental Wellness Tracker")

# CSV file for logging daily wellness
LOG_FILE = "wellness_logs.csv"

# ---------- Function to calculate sentiment ----------
def get_sentiment_score(journal_text: str) -> float:
    """
    Analyzes the journal text and returns sentiment polarity (-1 to +1)
    """
    analysis = TextBlob(journal_text)
    return analysis.polarity

# ---------- Function to calculate wellness score ----------
def calculate_wellness(sentiment: float, stress: int, sleep: float) -> int:
    """
    Combines sentiment, stress, and sleep to calculate wellness score (0-100)
    """
    stress_factor = max(0, 10 - stress) * 5
    sleep_factor = min(sleep, 8) * 5
    sentiment_score = int((sentiment + 1) * 50)  # scale -1→0, +1→100
    wellness_score = int((sentiment_score + stress_factor + sleep_factor) / 3)
    return wellness_score

# ---------- Function to generate personalized advice ----------
def generate_advice(wellness_score: int, sentiment: float) -> str:
    if wellness_score >= 75:
        return "You’re doing great today! Keep maintaining a balanced routine 🌞"
    elif wellness_score >= 50:
        return "Your wellness is moderate. Consider a short walk, some deep breathing, or journaling 📝"
    else:
        if sentiment < 0:
            return "It seems like you’re having a rough day. Try mindfulness exercises or talking to someone you trust 💬"
        else:
            return "Your wellness is low. Take a break, relax, and focus on self-care today 🧘‍♀️"

# ---------- Function to log daily wellness ----------
def log_daily_wellness(journal: str, stress: int, sleep: float, sentiment: float, wellness_score: int):
    """Append daily wellness data to CSV"""
    if not os.path.exists(LOG_FILE):
        df = pd.DataFrame(columns=["date", "journal", "stress", "sleep", "sentiment", "wellness_score"])
        df.to_csv(LOG_FILE, index=False)

    new_entry = pd.DataFrame([{
        "date": datetime.now().strftime("%Y-%m-%d"),
        "journal": journal,
        "stress": stress,
        "sleep": sleep,
        "sentiment": round(sentiment, 2),
        "wellness_score": wellness_score
    }])

    new_entry.to_csv(LOG_FILE, mode='a', header=False, index=False)

# ---------- API endpoint ----------
@app.get("/wellness")
def wellness(journal: str, stress: int, sleep: float):
    sentiment = get_sentiment_score(journal)
    score = calculate_wellness(sentiment, stress, sleep)
    advice = generate_advice(score, sentiment)

    # Log data
    log_daily_wellness(journal, stress, sleep, sentiment, score)

    return {
        "wellness_score": score,
        "advice": advice,
        "sentiment": round(sentiment, 2)
    }
