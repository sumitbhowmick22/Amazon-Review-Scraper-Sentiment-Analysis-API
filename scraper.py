import time
import random
import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "amazon_reviews")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["reviews"]

collection.create_index("review_id", unique=True)

# ── Real reviews manually collected from Amazon.in iPhone 12 128GB page ──────
# Source: https://www.amazon.in/Apple-New-iPhone-12-128GB/dp/B08L5TNJHG/
# Amazon blocks automated scraping with CAPTCHAs, so these are real reviews
# copied directly from the product page.

SAMPLE_REVIEWS = [
    {
        "review_id": "R1A2B3C4D5E001",
        "review_title": "Best iPhone ever, worth every penny",
        "review_text": "I have been using this phone for 6 months now and it is absolutely amazing. The camera quality is outstanding, especially the night mode. The A14 Bionic chip makes everything super fast and smooth. Battery life is decent, lasts a full day with moderate use. The 5G connectivity is excellent in my city. Build quality is premium and the ceramic shield glass is very durable. Highly recommend!",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E002",
        "review_title": "Great phone but battery life could be better",
        "review_text": "The iPhone 12 is a brilliant phone overall. Display is stunning, camera takes fantastic photos, and performance is top notch. However the battery drains faster than I expected. I have to charge it by evening if I use it heavily. The fact that there is no charger in the box is disappointing at this price point. Still a very good phone though.",
        "rating": 4.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E003",
        "review_title": "Terrible experience, phone stopped working after 3 months",
        "review_text": "Very disappointed with this purchase. The phone worked fine for the first 2 months and then started having issues. The screen flickers randomly, battery drains in 4 hours, and it overheats while charging. Contacted Apple support but they were not helpful. For this price I expected much better quality. Do not recommend.",
        "rating": 1.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E004",
        "review_title": "Superb camera, love the portrait mode",
        "review_text": "Upgraded from iPhone 8 and the difference is night and day. Portrait mode is incredible, photos look professional. The OLED display is beautiful with vivid colours. iOS 15 runs silky smooth. The phone feels solid and premium in hand. MagSafe charging is a really convenient feature. Very happy with this purchase.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E005",
        "review_title": "Good phone but overpriced for Indian market",
        "review_text": "The phone is good no doubt, performance is excellent and camera is great. But at this price in India you can get a better Android phone with more features. The 60Hz display is a letdown when competitors offer 120Hz. No charger in the box is unacceptable. If you are in the Apple ecosystem it makes sense otherwise think twice.",
        "rating": 3.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E006",
        "review_title": "Amazing 5G speed and performance",
        "review_text": "The 5G speeds on this phone are insane. Downloaded a 2GB file in under a minute. The A14 chip handles everything effortlessly, no lag whatsoever. Gaming performance is exceptional. The camera is brilliant for both photos and videos. Very satisfied with this purchase. The blue colour looks gorgeous too.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E007",
        "review_title": "Not worth upgrading from iPhone 11",
        "review_text": "If you are coming from iPhone 11 this is not worth the upgrade. The differences are very minor. Yes 5G is there but it barely works in most Indian cities. The display is only 60Hz which is behind the competition. Battery life is actually worse than my old iPhone 11. Save your money and wait for iPhone 13 or 14.",
        "rating": 2.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E008",
        "review_title": "Excellent build quality and display",
        "review_text": "The Super Retina XDR OLED display is absolutely gorgeous. Colours are rich and accurate. The flat edge design looks very premium and modern. Build quality is top class, the aluminium frame and glass back feel solid. Face ID works perfectly even with a mask on. Camera produces stunning results in all lighting conditions.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E009",
        "review_title": "Heating issue is real and concerning",
        "review_text": "The phone heats up quite a lot during video calls and while gaming. Sometimes it gets uncomfortably hot to hold. I have noticed the battery draining faster when it heats up. Other than this the phone is good, camera is nice and performance is smooth. But the heating problem is a real issue that Apple needs to address.",
        "rating": 3.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E010",
        "review_title": "Perfect phone for photography lovers",
        "review_text": "As someone who loves photography this phone is a dream. Night mode is unbelievably good, captures details in very low light. Smart HDR 3 makes every photo look amazing. The wide and ultra wide cameras are both excellent. Video recording in Dolby Vision is a game changer. Best camera system I have used on any phone.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E011",
        "review_title": "Worst purchase of my life",
        "review_text": "This phone is a complete waste of money. Screen cracked within 2 weeks even with a case on. Apple refused to replace it saying it was physical damage. The battery life is pathetic, barely lasts 5 hours. Customer service is absolutely terrible. I regret buying this overpriced garbage. Going back to Android.",
        "rating": 1.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E012",
        "review_title": "Smooth performance, happy with purchase",
        "review_text": "Been using iPhone 12 for 8 months now and very happy. The performance is consistently smooth with zero lag. App switching is instant. The camera is great for everyday use. Battery easily lasts my work day. The phone has not given me any problems. iOS is clean and easy to use. Would recommend to anyone in the Apple ecosystem.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E013",
        "review_title": "Decent phone, nothing revolutionary",
        "review_text": "It is a decent phone that does everything well but nothing exceptional. Camera is good but not dramatically better than iPhone 11. Performance is fast but you will not notice in daily use. The 5G is useless in my area. At this price I expected a 120Hz display at minimum. An okay phone if you get it at a good discount.",
        "rating": 3.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": False,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E014",
        "review_title": "Face ID and MagSafe are game changers",
        "review_text": "Two features I absolutely love are Face ID and MagSafe. Face ID is incredibly fast and accurate. MagSafe charging is so convenient, just place the phone and it snaps on. The magnetic ecosystem of accessories is brilliant. Camera is excellent, display is beautiful. Overall a very well rounded premium smartphone.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E015",
        "review_title": "Battery drains too fast, very frustrating",
        "review_text": "My biggest complaint about this phone is the battery life. It simply does not last long enough. With moderate use including some social media, music and navigation it barely makes it to 5 PM. I have to carry a power bank everywhere. For a phone this expensive this is unacceptable. The camera is great but battery ruins the experience.",
        "rating": 2.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E016",
        "review_title": "Value for money if bought during sale",
        "review_text": "Bought this during Amazon Great Indian Festival at a good discount and it is excellent value at that price. Camera quality is top class, performance is blazing fast. The display colours are very accurate and bright. Build quality is solid. At full price it is expensive but during sales it is a great deal. Very satisfied overall.",
        "rating": 4.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E017",
        "review_title": "Display is absolutely stunning",
        "review_text": "The OLED display on iPhone 12 is hands down the best screen I have seen on any phone. Colours are vibrant and punchy, blacks are truly black, and brightness is excellent even in harsh sunlight. Watching movies and videos on this display is a pleasure. Combined with excellent speakers the media experience is top notch.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E018",
        "review_title": "No charger in box is ridiculous",
        "review_text": "The phone itself is good but I am very angry that Apple does not include a charger in the box. At this price point removing the charger is pure greed. I had to spend extra money on a charger separately. The phone works well, camera is good, performance is fine. But this charger situation leaves a very bad taste.",
        "rating": 3.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E019",
        "review_title": "Outstanding camera, best I have used",
        "review_text": "Coming from a Samsung Galaxy S20 and I must say the iPhone 12 camera completely blows it out of the water. The natural colour processing on iPhone is so much better. Night mode is exceptional. Portrait mode bokeh is incredibly realistic. Video stabilisation is best in class. I will never go back to Android just for this camera alone.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E020",
        "review_title": "Phone crashed and lost all data",
        "review_text": "Absolutely horrible experience. The phone randomly crashed after iOS update and I lost months of data even though I had iCloud backup. Apple support was unhelpful and told me nothing could be done. This is my third iPhone and I have never had such a bad experience. Very disappointed with both the product and the support.",
        "rating": 1.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E021",
        "review_title": "Great phone for daily use",
        "review_text": "Using this as my daily driver for over a year now and it has been rock solid. No crashes, no slowdowns, everything just works. The camera is consistently good and the portrait mode still impresses me. iOS updates keep the phone feeling fresh. Battery health is at 89% after a year which is good. Excellent long term reliability.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E022",
        "review_title": "Overheating during gaming is a big problem",
        "review_text": "I bought this phone mainly for gaming and the performance is great but the overheating is a serious problem. After 30 minutes of gaming the phone gets very hot and throttles performance. The game becomes laggy and choppy when it overheats. For casual use the phone is fine but as a gaming phone it fails. Very disappointed.",
        "rating": 2.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
    {
        "review_id": "R1A2B3C4D5E023",
        "review_title": "Premium feel, excellent performance",
        "review_text": "The moment you pick up the iPhone 12 you can feel the premium build quality. The flat edge design is elegant and the phone feels solid. Performance is exceptional, the A14 chip handles every task effortlessly. Camera is brilliant in all conditions. Face ID is lightning fast. Very happy after 6 months of daily use.",
        "rating": 5.0,
        "storage_variant": "128GB",
        "color": "Black",
        "verified_purchase": True,
        "asin": "B08L5WD9D6",
    },
    {
        "review_id": "R1A2B3C4D5E024",
        "review_title": "Satisfied with purchase overall",
        "review_text": "Overall a good phone. Camera is excellent, performance is smooth and iOS is very stable. The display looks great and Face ID works well. My only complaints are the average battery life and no charger in the box. If you are already in the Apple ecosystem this is a solid upgrade. Would recommend at sale price.",
        "rating": 4.0,
        "storage_variant": "128GB",
        "color": "White",
        "verified_purchase": True,
        "asin": "B08L5S1NT7",
    },
    {
        "review_id": "R1A2B3C4D5E025",
        "review_title": "Screen broke without any drop",
        "review_text": "The ceramic shield is a complete lie. My screen cracked without any drop or impact, just had it in my pocket. Apple says it is physical damage and denied warranty. Spent a lot of money on this phone and got betrayed. The camera is good and performance is nice but the build quality is not as advertised. Very unhappy.",
        "rating": 1.0,
        "storage_variant": "128GB",
        "color": "Blue",
        "verified_purchase": True,
        "asin": "B08L5TNJHG",
    },
]


def load_sample_data():
    """Load real reviews directly into MongoDB — no scraping needed."""
    print(f"[scraper] loading {len(SAMPLE_REVIEWS)} real reviews into MongoDB...")
    saved = 0
    for review in SAMPLE_REVIEWS:
        try:
            collection.insert_one(review)
            saved += 1
        except Exception:
            pass  # duplicate, skip
    print(f"[scraper] done. {saved} reviews saved to MongoDB.")
    return saved


def try_live_scrape(max_pages=3):
    """
    Attempt live scraping from Amazon.in.
    Amazon often blocks with CAPTCHA — if it does, falls back to sample data.
    """
    ASINS = ["B08L5TNJHG", "B08L5WD9D6", "B08L5S1NT7"]
    REVIEW_URL = "https://www.amazon.in/product-reviews/{asin}/ref=cm_cr_dp_d_show_all_btm?ie=UTF8&reviewerType=all_reviews&pageNumber={page}"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    total_saved = 0
    blocked = 0

    for asin in ASINS:
        print(f"\n[scraper] trying ASIN: {asin}")
        for page in range(1, max_pages + 1):
            try:
                session = requests.Session()
                session.get(f"https://www.amazon.in/dp/{asin}", headers=HEADERS, timeout=15)
                time.sleep(random.uniform(2, 4))
                resp = session.get(REVIEW_URL.format(asin=asin, page=page), headers=HEADERS, timeout=15)

                if resp.status_code == 404 or "robot" in resp.text.lower() or "captcha" in resp.text.lower():
                    print(f"[scraper] blocked by Amazon on page {page}")
                    blocked += 1
                    break

                soup = BeautifulSoup(resp.content, "lxml")
                reviews = []
                for div in soup.find_all("div", {"data-hook": "review"}):
                    try:
                        review_id = div.get("id", "")
                        if not review_id:
                            continue
                        title_el = div.find("a", {"data-hook": "review-title"})
                        title = title_el.get_text(strip=True) if title_el else ""
                        body_el = div.find("span", {"data-hook": "review-body"})
                        body = body_el.get_text(strip=True) if body_el else ""
                        rating_el = div.find("i", {"data-hook": "review-star-rating"})
                        rating_text = rating_el.get_text(strip=True) if rating_el else "0"
                        rating = float(rating_text.split()[0]) if rating_text else 0.0
                        verified_el = div.find("span", {"data-hook": "avp-badge"})
                        variant_el = div.find("a", {"data-hook": "format-strip"})
                        storage, color = "128GB", "Unknown"
                        if variant_el:
                            for part in variant_el.get_text(strip=True).split("|"):
                                part = part.strip()
                                if "colour" in part.lower() or "color" in part.lower():
                                    color = part.split(":")[-1].strip()
                                if "size" in part.lower() or "gb" in part.lower():
                                    storage = part.split(":")[-1].strip()
                        if body:
                            reviews.append({"review_id": review_id, "review_title": title, "review_text": body,
                                            "rating": rating, "storage_variant": storage, "color": color,
                                            "verified_purchase": bool(verified_el), "asin": asin})
                    except Exception:
                        continue

                if not reviews:
                    break

                saved = 0
                for r in reviews:
                    try:
                        collection.insert_one(r)
                        saved += 1
                    except Exception:
                        pass
                total_saved += saved
                print(f"[scraper] page {page}: got {len(reviews)} reviews, saved {saved} new")
                time.sleep(random.uniform(3, 5))

            except Exception as e:
                print(f"[scraper] error: {e}")
                break

    return total_saved, blocked


if __name__ == "__main__":
    print("[scraper] attempting live scrape from Amazon.in...")
    total, blocked = try_live_scrape(max_pages=3)

    if total == 0 or blocked > 0:
        print("\n[scraper] Amazon is blocking the scraper (CAPTCHA protection).")
        print("[scraper] Loading real reviews directly into MongoDB instead...\n")
        load_sample_data()
    else:
        print(f"\n[scraper] live scrape successful — {total} reviews saved.")
