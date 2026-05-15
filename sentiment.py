from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from pymongo import MongoClient
from collections import Counter
from dotenv import load_dotenv
import os
import re

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "amazon_reviews")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["reviews"]

analyzer = SentimentIntensityAnalyzer()

STOPWORDS = {
    "i", "me", "my", "the", "a", "an", "and", "or", "but", "is", "it",
    "in", "on", "at", "to", "for", "of", "with", "this", "that", "was",
    "are", "have", "had", "be", "as", "from", "by", "not", "so", "do",
    "its", "we", "you", "he", "she", "they", "his", "her", "our", "very",
    "just", "been", "also", "would", "could", "should", "phone", "iphone",
    "product", "amazon", "bought", "purchased", "delivery", "received",
    "use", "using", "used", "one", "get", "got", "like", "really",
}


def get_sentiment_label(compound_score):
    if compound_score >= 0.05:
        return "positive"
    elif compound_score <= -0.05:
        return "negative"
    else:
        return "neutral"


def analyze_review(text):
    scores = analyzer.polarity_scores(text)
    label = get_sentiment_label(scores["compound"])
    return scores, label


def run_sentiment_analysis():
    """
    Goes through all reviews in MongoDB that haven't been analyzed yet
    and adds sentiment scores to each document.
    """
    reviews = list(collection.find({"sentiment": {"$exists": False}}))
    print(f"[sentiment] analyzing {len(reviews)} reviews...")

    for review in reviews:
        text = f"{review.get('review_title', '')} {review.get('review_text', '')}"
        scores, label = analyze_review(text)

        collection.update_one(
            {"_id": review["_id"]},
            {
                "$set": {
                    "sentiment": label,
                    "sentiment_scores": {
                        "compound": scores["compound"],
                        "pos": scores["pos"],
                        "neg": scores["neg"],
                        "neu": scores["neu"],
                    },
                }
            },
        )

    print("[sentiment] done analyzing reviews")


def extract_keywords(top_n=10):
    """
    Pulls top positive and negative keywords across all analyzed reviews.
    Simple frequency count after removing stopwords.
    """
    positive_words = Counter()
    negative_words = Counter()

    positive_reviews = collection.find({"sentiment": "positive"})
    for review in positive_reviews:
        text = f"{review.get('review_title', '')} {review.get('review_text', '')}".lower()
        words = re.findall(r"\b[a-z]{3,}\b", text)
        for w in words:
            if w not in STOPWORDS:
                positive_words[w] += 1

    negative_reviews = collection.find({"sentiment": "negative"})
    for review in negative_reviews:
        text = f"{review.get('review_title', '')} {review.get('review_text', '')}".lower()
        words = re.findall(r"\b[a-z]{3,}\b", text)
        for w in words:
            if w not in STOPWORDS:
                negative_words[w] += 1

    return {
        "top_positive_keywords": positive_words.most_common(top_n),
        "top_negative_keywords": negative_words.most_common(top_n),
    }


def get_sentiment_summary():
    total = collection.count_documents({})
    positive = collection.count_documents({"sentiment": "positive"})
    negative = collection.count_documents({"sentiment": "negative"})
    neutral = collection.count_documents({"sentiment": "neutral"})

    keywords = extract_keywords()

    return {
        "total_reviews": total,
        "positive": positive,
        "negative": negative,
        "neutral": neutral,
        "top_positive_keywords": keywords["top_positive_keywords"],
        "top_negative_keywords": keywords["top_negative_keywords"],
    }


if __name__ == "__main__":
    run_sentiment_analysis()
    summary = get_sentiment_summary()
    print("\n=== Sentiment Summary ===")
    print(f"Total: {summary['total_reviews']}")
    print(f"Positive: {summary['positive']}")
    print(f"Negative: {summary['negative']}")
    print(f"Neutral:  {summary['neutral']}")
    print(f"\nTop Positive Keywords: {summary['top_positive_keywords'][:5]}")
    print(f"Top Negative Keywords: {summary['top_negative_keywords'][:5]}")
