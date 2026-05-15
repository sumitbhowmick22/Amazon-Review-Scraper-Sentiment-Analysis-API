# EnterpriseBot Task — Amazon Review AI

Hey! This is my submission for the Python Developer (AI & LLM Applications) assessment at Enterprise Bot.

The task was to build a system that scrapes Apple iPhone 12 reviews from Amazon, stores them in MongoDB, runs sentiment analysis using HuggingFace, extracts keywords, and exposes two REST APIs. Here's everything you need to know to run it.

---

## What This Project Does

1. **Scrapes reviews** from the Amazon iPhone 12 product page
2. **Stores them** in a MongoDB database with all required fields
3. **Analyzes sentiment** of each review using a HuggingFace transformer model
4. **Extracts keywords** — top positive and negative words using TF-IDF
5. **Exposes two APIs** via FastAPI — one for sentiment analysis, one for review retrieval

---

## Project Structure

```
enterprisebot_task/
│
├── app/
│   ├── scraper/
│   │   └── parse_html_to_mongodb.py   # Reads saved Amazon HTML pages and loads reviews into MongoDB
│   │
│   ├── database/
│   │   └── mongodb.py                 # Handles all MongoDB connections and queries
│   │
│   ├── nlp/
│   │   ├── sentiment_analyzer.py      # HuggingFace DistilBERT sentiment model
│   │   └── keyword_extractor.py       # TF-IDF based keyword extraction
│   │
│   ├── api/
│   │   ├── routes.py                  # Both API endpoint definitions
│   │   └── main.py                    # FastAPI app startup
│   │
│   └── utils/
│       └── text_cleaner.py            # Cleans raw review text before saving
│
├── html_pages/                        # Put your saved Amazon HTML files here
├── requirements.txt
├── start_mongodb.bat                  # Double-click this to start MongoDB on Windows
└── README.md
```

---

## Tech Stack

- **Python 3.10+**
- **FastAPI** — REST API framework
- **MongoDB + PyMongo** — database storage
- **BeautifulSoup** — HTML parsing
- **HuggingFace Transformers** — sentiment analysis model
- **scikit-learn** — TF-IDF keyword extraction

---

## How to Run This

### Prerequisites
- Python 3.10 or above installed
- MongoDB installed (download here: https://www.mongodb.com/try/download/community)

---

### Step 1 — Install dependencies

```bash
cd enterprisebot_task
pip install -r requirements.txt
```

This will take a few minutes the first time, especially downloading PyTorch and HuggingFace.

---

### Step 2 — Start MongoDB

**Option A** — Double-click `start_mongodb.bat` in the project folder (easiest on Windows)

**Option B** — Run manually in PowerShell:
```powershell
& "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe" --dbpath "C:\data\db"
```

You'll know it's ready when you see this line in the output:
```
"msg":"Waiting for connections","attr":{"port":27017}
```
Keep this window open and open a new terminal for the next steps.

---

### Step 3 — Load Reviews into MongoDB

Since Amazon blocks automated scrapers, the approach here is to save the review pages manually from your browser and let the parser extract everything.

**How to save Amazon review pages:**
1. Open this URL in Chrome: https://www.amazon.in/product-reviews/B08L5TNJHG
2. Press Ctrl + S and choose "Webpage, Single File"
3. Move the downloaded .html file into the html_pages/ folder
4. Repeat for page 2, page 3 etc. if you want more reviews

**Then run the parser:**
```bash
python app/scraper/parse_html_to_mongodb.py
```

This will read all .html files from the html_pages/ folder, extract the following fields from every review, and save them directly into MongoDB:

- Review Title
- Review Text
- Rating (1 to 5 stars)
- Storage Variant (64GB / 128GB / 256GB)
- Color
- Verified Purchase (True / False)

You'll see a preview of every review printed in the terminal before saving.

---

### Step 4 — Start the API Server

```bash
uvicorn app.api.main:app --reload
```

Once it starts, open your browser and go to:

http://localhost:8000/docs

This opens the Swagger UI where you can test both APIs interactively.

---

### Step 5 — Run Bulk Sentiment Analysis

Before the keyword API works, you need to label all the reviews with their sentiment. Just hit this endpoint once:

```bash
curl -X POST http://localhost:8000/api/v1/analyze/bulk
```

Or click POST /api/v1/analyze/bulk then Try it out then Execute in the Swagger UI.

This runs the HuggingFace model on every review in MongoDB and saves the result back.

---

## The Two APIs

### API 1 — Sentiment Analysis

Give it any review text and it tells you whether it's positive or negative.

**Endpoint:** POST /api/v1/analyze

**Request:**
```json
{
  "review": "This phone is absolutely amazing, the camera quality is superb!"
}
```

**Response:**
```json
{
  "sentiment": "positive",
  "confidence": 0.9987
}
```

The model used is distilbert-base-uncased-finetuned-sst-2-english from HuggingFace — a lightweight but accurate transformer model trained specifically for sentiment classification.

---

### API 2 — Review Retrieval

Fetch reviews from MongoDB with optional filters. All filters are optional — use any combination or none at all.

**Endpoint:** GET /api/v1/reviews

**Example requests:**
```
GET /api/v1/reviews
GET /api/v1/reviews?color=Blue
GET /api/v1/reviews?rating=5
GET /api/v1/reviews?color=Blue&storage_variant=128GB&rating=5
```

**Example response:**
```json
[
  {
    "review_title": "Best iPhone I have ever used",
    "review_text": "The camera quality is outstanding and battery lasts all day...",
    "rating": 5,
    "storage_variant": "128GB",
    "color": "Blue",
    "verified_purchase": true,
    "sentiment": "positive",
    "confidence": 0.9976,
    "created_at": "2026-03-13T10:00:00"
  }
]
```

---

## How the Sentiment Analysis Works

The model used is DistilBERT fine-tuned on the Stanford Sentiment Treebank (SST-2) dataset. DistilBERT is a smaller, faster version of BERT that retains about 97% of its accuracy at 40% less size.

When you call /analyze, the review text gets tokenized and passed through the transformer. The model outputs a probability score for POSITIVE and NEGATIVE — whichever is higher becomes the predicted label, and that score becomes the confidence value.

For bulk processing, reviews are processed in batches of 16 to avoid memory issues. The model is loaded once when the server starts and stays in memory for fast responses.

---

## How the Keyword Extraction Works

The keyword extraction uses TF-IDF (Term Frequency – Inverse Document Frequency).

The basic idea is: a word is important if it appears a lot in one group (say, negative reviews) but not much across all reviews overall. This filters out generic words like "phone" or "product" that appear everywhere, and surfaces words that are specific to positive or negative sentiment — things like "camera quality" or "battery drain".

The steps are:
1. Reviews are grouped by sentiment label (positive vs negative)
2. Text is cleaned — lowercased, punctuation removed
3. A TF-IDF vectorizer is fitted on each group separately
4. Terms are ranked by their total TF-IDF score across the group
5. Top 10 terms per group are returned — supports bigrams like "battery life"

---

## Verify Data in MongoDB

```bash
# Open MongoDB shell
& "C:\Program Files\MongoDB\Server\8.2\bin\mongosh.exe"

# Switch to the database
use amazon_reviews_db

# Check how many reviews are saved
db.reviews.countDocuments()

# See one full review document
db.reviews.findOne()

# Filter examples
db.reviews.find({ color: "Blue" }).count()
db.reviews.find({ rating: 5 }).count()
db.reviews.find({ sentiment: "positive" }).count()
```

---

## Notes

- The html_pages/ folder is where you drop saved Amazon review pages. The parser handles multiple files at once, so save as many pages as you want for a larger dataset.
- The HuggingFace model (~250MB) is downloaded automatically on first run and cached locally for future use.
- A parsed_reviews.json file is also created as a backup every time the parser runs.
- All API endpoints are documented interactively at http://localhost:8000/docs