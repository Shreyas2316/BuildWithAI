from fastapi import FastAPI
import pickle
import urllib.parse
import requests
import re

app = FastAPI()

# Load model
model = pickle.load(open("model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

# Clean text function (same as training)
def wordopt(text):  
    text = text.lower()
    text = re.sub(r'\W', ' ', text)
    return text

# Real-time news check
def check_news_api(claim):
    url = f"https://newsapi.org/v2/everything?q={claim}&sortBy=popularity&language=en&apiKey=fbd2980123824b88af3cfa1dbad38dd0"
    res = requests.get(url).json()
    print("FULL RESPONSE:", res)
    articles = res.get("articles", [])
            
    trusted = ["bbc", "reuters", "hindu", "ndtv"]
    
    trusted_articles = []

    for art in articles:
        source = art["source"]["name"].lower()
        if any(t in source for t in trusted):
            trusted_articles.append({
                "title": art["title"],
                "source": art["source"]["name"],
                "url": art["url"]
            })

    return trusted_articles

# Main API
@app.post("/predict")
def predict(news: str):

    keywords = news.lower()
    keywords = keywords.replace("reports", "")
    keywords = keywords.replace("increase", "")
    keywords = keywords.replace("in", "")

    claim = urllib.parse.quote(keywords)   # better query

    articles = check_news_api(claim)

    source_count = len(articles)

    if source_count >= 3:
        final = "Verified Real ✅"

    elif source_count >= 1:
        final = "Likely Real 🟡"

    else:
        final = "Unverified ⚠️"

    return {
        "trusted_sources_found": source_count,
        "final_decision": final,
        "articles": articles[:3]
    }