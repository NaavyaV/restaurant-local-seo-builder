#!/usr/bin/env python3
"""Page One Builder: 10 keywords on Google Maps (SEO + AEO) for a local restaurant.

Usage:
    python page_one_builder.py serve
    python page_one_builder.py list
    python page_one_builder.py demo
    python page_one_builder.py keywords -r chettinad
    python page_one_builder.py build -r chettinad --rankings out/chettinad/rankings.csv
"""

import argparse
import csv
import hashlib
import html
import json
import os
import random
import re
import sys
from pathlib import Path

OUT_DIR = Path(__file__).parent / "out"
DEFAULT_MODEL = "gemini-3.8-flash"

# --------------------------------------------------------------------------------------
# Sample data (fictional restaurants and competitors; replace with real data via --csv)
# --------------------------------------------------------------------------------------

RESTAURANTS = {
    "chettinad": {
        "name": "Sample Chettinad Kitchen",
        "signature": "biryani",
        "cuisine": "South Indian (Chettinad)",
        "cuisine_short": "South Indian",
        "address": "2100 N Coit Rd, Suite 110",
        "city": "Richardson", "state": "TX", "zip": "75080",
        "lat": 32.9857, "lng": -96.7502,
        "phone": "(972) 555-0142",
        "website": "https://chettinadkitchen.example.com",
        "menu_link": "https://chettinadkitchen.example.com/menu",
        "nearby": ["Plano", "UTD"],
        "landmark": "UT Dallas",
        "features": ["halal", "lunch buffet", "open till 11 PM", "near UT Dallas"],
        "hours": {"open": "11:00", "close": "23:00", "days": "Mo-Su"},
        "menu": [
            {"item": "Chicken Biryani", "price": 14.99, "desc": "Rice and chicken."},
            {"item": "Chettinad Chicken", "price": 15.99, "desc": "Spicy chicken curry."},
            {"item": "Masala Dosa", "price": 10.99, "desc": "Dosa with potato."},
            {"item": "Kothu Parotta", "price": 12.99, "desc": "Chopped parotta."},
            {"item": "Lunch Buffet", "price": 13.99, "desc": "Weekday buffet."},
        ],
        "profile": {
            "categories": ["Indian restaurant"],
            "description": "Family restaurant serving Indian food in Richardson.",
            "photos": 12, "reviews": 86, "rating": 4.4, "posts_last_30d": 0,
            "review_keywords": ["biryani", "spicy", "friendly", "dosa"],
        },
        "competitors": [
            {"name": "Biryani Pot Plano", "categories": ["Indian restaurant", "Halal restaurant", "Biryani restaurant"],
             "description": "Halal Hyderabadi biryani, open late.", "photos": 140, "reviews": 612, "rating": 4.5,
             "posts_last_30d": 4, "review_keywords": ["halal", "biryani", "late night", "goat"],
             "menu": "chicken biryani goat biryani halal", "hours": {"open": "11:00", "close": "02:00"}},
            {"name": "Dosa Corner Richardson", "categories": ["South Indian restaurant", "Vegetarian restaurant"],
             "description": "South Indian dosa, idli and lunch thali.", "photos": 95, "reviews": 340, "rating": 4.6,
             "posts_last_30d": 2, "review_keywords": ["dosa", "lunch", "south indian", "chutney"],
             "menu": "masala dosa idli vada lunch thali", "hours": {"open": "10:30", "close": "21:30"}},
            {"name": "Spice Route Grill", "categories": ["Indian restaurant", "Buffet restaurant"],
             "description": "Indian lunch buffet near UTD.", "photos": 70, "reviews": 290, "rating": 4.2,
             "posts_last_30d": 1, "review_keywords": ["buffet", "lunch", "naan"],
             "menu": "lunch buffet butter chicken naan", "hours": {"open": "11:00", "close": "22:00"}},
            {"name": "Madras Pavilion", "categories": ["South Indian restaurant", "Indian restaurant"],
             "description": "Chettinad and Madras specialties in Richardson.", "photos": 120, "reviews": 505,
             "rating": 4.3, "posts_last_30d": 0, "review_keywords": ["chettinad", "spicy", "parotta"],
             "menu": "chettinad chicken kothu parotta biryani", "hours": {"open": "11:30", "close": "22:00"}},
        ],
    },
    "pho": {
        "name": "Sample Pho House",
        "signature": "pho",
        "cuisine": "Vietnamese",
        "cuisine_short": "Vietnamese",
        "address": "3300 W Walnut St",
        "city": "Garland", "state": "TX", "zip": "75042",
        "lat": 32.9126, "lng": -96.6789,
        "phone": "(469) 555-0187",
        "website": "https://phohouse.example.com",
        "menu_link": "https://phohouse.example.com/menu",
        "nearby": ["Richardson", "Dallas"],
        "landmark": "Firewheel",
        "features": ["vegan options", "open till 10 PM", "family owned", "takeout"],
        "hours": {"open": "10:00", "close": "22:00", "days": "Mo-Su"},
        "menu": [
            {"item": "Pho Tai", "price": 13.5, "desc": "Beef noodle soup."},
            {"item": "Banh Mi", "price": 8.0, "desc": "Sandwich."},
            {"item": "Bun Bo Hue", "price": 14.5, "desc": "Spicy soup."},
            {"item": "Vegan Pho", "price": 12.5, "desc": "Vegetable soup."},
        ],
        "profile": {
            "categories": ["Vietnamese restaurant"],
            "description": "Vietnamese restaurant in Garland.",
            "photos": 30, "reviews": 210, "rating": 4.5, "posts_last_30d": 1,
            "review_keywords": ["pho", "broth", "fast"],
        },
        "competitors": [
            {"name": "Pho Bac Garland", "categories": ["Vietnamese restaurant", "Pho restaurant"],
             "description": "Pho and banh mi since 1998.", "photos": 260, "reviews": 1400, "rating": 4.5,
             "posts_last_30d": 3, "review_keywords": ["pho", "banh mi", "broth"],
             "menu": "pho tai banh mi bun bo hue", "hours": {"open": "09:00", "close": "21:00"}},
            {"name": "Saigon Noodle Bar", "categories": ["Vietnamese restaurant", "Noodle shop", "Vegan restaurant"],
             "description": "Vegan pho and noodle bowls.", "photos": 110, "reviews": 520, "rating": 4.6,
             "posts_last_30d": 4, "review_keywords": ["vegan", "pho", "late night"],
             "menu": "vegan pho tofu bun", "hours": {"open": "11:00", "close": "23:30"}},
            {"name": "Banh Mi Express", "categories": ["Sandwich shop", "Vietnamese restaurant"],
             "description": "Fresh banh mi near Firewheel.", "photos": 80, "reviews": 330, "rating": 4.4,
             "posts_last_30d": 1, "review_keywords": ["banh mi", "cheap", "fast"],
             "menu": "banh mi boba spring rolls", "hours": {"open": "08:00", "close": "20:00"}},
        ],
    },
    "taqueria": {
        "name": "Sample Taqueria El Sol",
        "signature": "tacos",
        "cuisine": "Mexican (street tacos)",
        "cuisine_short": "Mexican",
        "address": "1500 E Spring Valley Rd",
        "city": "Richardson", "state": "TX", "zip": "75081",
        "lat": 32.9395, "lng": -96.7097,
        "phone": "(972) 555-0119",
        "website": "",
        "menu_link": "",
        "nearby": ["Dallas", "UTD"],
        "landmark": "UT Dallas",
        "features": ["breakfast tacos", "open till midnight weekends", "cash and card", "patio"],
        "hours": {"open": "07:00", "close": "22:00", "days": "Mo-Su"},
        "menu": [
            {"item": "Al Pastor Tacos", "price": 9.5, "desc": "Three tacos."},
            {"item": "Breakfast Tacos", "price": 6.0, "desc": "Egg tacos."},
            {"item": "Birria Quesatacos", "price": 13.0, "desc": "With consome."},
            {"item": "Horchata", "price": 3.5, "desc": "Drink."},
        ],
        "profile": {
            "categories": ["Mexican restaurant"],
            "description": "",
            "photos": 8, "reviews": 45, "rating": 4.7, "posts_last_30d": 0,
            "review_keywords": ["tacos", "cheap", "authentic"],
        },
        "competitors": [
            {"name": "Taqueria La Ventana", "categories": ["Taco restaurant", "Mexican restaurant"],
             "description": "Street tacos and birria, open late.", "photos": 400, "reviews": 2100, "rating": 4.5,
             "posts_last_30d": 3, "review_keywords": ["birria", "al pastor", "late night"],
             "menu": "birria al pastor street tacos", "hours": {"open": "10:00", "close": "02:00"}},
            {"name": "Tacos y Mas", "categories": ["Mexican restaurant", "Breakfast restaurant"],
             "description": "Breakfast tacos from 6 AM.", "photos": 90, "reviews": 380, "rating": 4.3,
             "posts_last_30d": 1, "review_keywords": ["breakfast tacos", "coffee", "fast"],
             "menu": "breakfast tacos migas chilaquiles", "hours": {"open": "06:00", "close": "15:00"}},
            {"name": "El Rey Birria", "categories": ["Taco restaurant", "Birria restaurant"],
             "description": "Birria tacos and consome.", "photos": 150, "reviews": 640, "rating": 4.6,
             "posts_last_30d": 2, "review_keywords": ["birria", "consome", "quesatacos"],
             "menu": "birria quesatacos consome", "hours": {"open": "11:00", "close": "23:00"}},
        ],
    },
}

GROUPS = ["dish", "cuisine+area", "need"]

LANGS = {"en": ("English", "English"), "hi": ("Hindi", "हिन्दी"), "ta": ("Tamil", "தமிழ்"),
         "te": ("Telugu", "తెలుగు"), "kn": ("Kannada", "ಕನ್ನಡ"), "ml": ("Malayalam", "മലയാളം")}

UI_KEYS = ["keywords", "standing", "grid", "gaps", "content", "schema", "plan", "copy", "plan_cta",
           "profile", "review", "menu", "faq", "photos", "week"]
UI = {
    "en": ["Keywords", "Where it stands", "Rank grid", "Gaps", "Content", "Schema", "Plan", "Copy", "30-day plan",
           "Business Profile description", "Review request", "Menu descriptions", "FAQ", "Photo ideas", "Week"],
    "hi": ["कीवर्ड", "अभी की स्थिति", "रैंक ग्रिड", "कमियाँ", "सामग्री", "स्कीमा", "योजना", "कॉपी", "30-दिन की योजना",
           "बिज़नेस प्रोफ़ाइल विवरण", "रिव्यू अनुरोध", "मेन्यू विवरण", "सामान्य प्रश्न", "फ़ोटो सुझाव", "सप्ताह"],
    "ta": ["முக்கியச் சொற்கள்", "தற்போதைய நிலை", "தரவரிசை வரைபடம்", "குறைபாடுகள்", "உள்ளடக்கம்", "ஸ்கீமா", "திட்டம்", "நகலெடு",
           "30 நாள் திட்டம்", "வணிக சுயவிவர விளக்கம்", "மதிப்பாய்வு கோரிக்கை", "மெனு விளக்கங்கள்", "அடிக்கடி கேட்கப்படும் கேள்விகள்",
           "புகைப்பட யோசனைகள்", "வாரம்"],
    "te": ["కీవర్డ్‌లు", "ప్రస్తుత స్థానం", "ర్యాంక్ గ్రిడ్", "లోపాలు", "కంటెంట్", "స్కీమా", "ప్రణాళిక", "కాపీ", "30 రోజుల ప్రణాళిక",
           "బిజినెస్ ప్రొఫైల్ వివరణ", "రివ్యూ అభ్యర్థన", "మెనూ వివరణలు", "తరచుగా అడిగే ప్రశ్నలు", "ఫోటో ఆలోచనలు", "వారం"],
    "kn": ["ಕೀವರ್ಡ್‌ಗಳು", "ಪ್ರಸ್ತುತ ಸ್ಥಾನ", "ರ್ಯಾಂಕ್ ಗ್ರಿಡ್", "ಕೊರತೆಗಳು", "ವಿಷಯ", "ಸ್ಕೀಮಾ", "ಯೋಜನೆ", "ನಕಲಿಸಿ", "30 ದಿನಗಳ ಯೋಜನೆ",
           "ವ್ಯಾಪಾರ ಪ್ರೊಫೈಲ್ ವಿವರಣೆ", "ವಿಮರ್ಶೆ ವಿನಂತಿ", "ಮೆನು ವಿವರಣೆಗಳು", "ಪದೇ ಪದೇ ಕೇಳುವ ಪ್ರಶ್ನೆಗಳು", "ಫೋಟೋ ಆಲೋಚನೆಗಳು", "ವಾರ"],
    "ml": ["കീവേഡുകൾ", "നിലവിലെ സ്ഥാനം", "റാങ്ക് ഗ്രിഡ്", "കുറവുകൾ", "ഉള്ളടക്കം", "സ്കീമ", "പദ്ധതി", "പകർത്തുക", "30 ദിവസത്തെ പദ്ധതി",
           "ബിസിനസ് പ്രൊഫൈൽ വിവരണം", "റിവ്യൂ അഭ്യർത്ഥന", "മെനു വിവരണങ്ങൾ", "പതിവ് ചോദ്യങ്ങൾ", "ഫോട്ടോ ആശയങ്ങൾ", "ആഴ്ച"],
}


def ui(lang):
    return dict(zip(UI_KEYS, UI.get(lang, UI["en"])))

# --------------------------------------------------------------------------------------
# Config / AI client
# --------------------------------------------------------------------------------------


def load_dotenv(path=Path(__file__).parent / ".env"):
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class AI:
    """Gemini wrapper. Falls back to templates when there is no key or --offline is set."""

    def __init__(self, offline=False):
        self.client = None
        self.model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
        key = os.getenv("GEMINI_API_KEY")
        if offline or not key:
            return
        try:
            from google import genai
            self.client = genai.Client(api_key=key, http_options={"timeout": 20_000})
        except ImportError:
            print("google-genai not installed; running offline. pip install google-genai", file=sys.stderr)

    @property
    def on(self):
        return self.client is not None

    def json(self, prompt):
        from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
        last = None
        for model in dict.fromkeys([self.model, "gemini-3.1-flash-lite"]):
            try:
                def call(m=model):
                    return self.client.models.generate_content(
                        model=m, contents=prompt,
                        config={"response_mime_type": "application/json"},
                    )
                with ThreadPoolExecutor(max_workers=1) as pool:
                    reply = pool.submit(call).result(timeout=25)
                if model != self.model:
                    print(f"Using {model}.", file=sys.stderr)
                    self.model = model
                return parse_json(reply.text)
            except FuturesTimeout:
                last = TimeoutError(f"{model} timed out after 25s")
                print(f"AI call timed out on {model}.", file=sys.stderr)
            except Exception as e:  # network errors, bad JSON, quota, busy or retired model
                last = e
        print(f"AI call failed ({str(last)[:160]}); using offline output.", file=sys.stderr)
        return None


def parse_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"(\{.*\}|\[.*\])", text, re.S)
        if not m:
            raise
        return json.loads(m.group(1))


# --------------------------------------------------------------------------------------
# Restaurant loading
# --------------------------------------------------------------------------------------


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load_csv_restaurants(path):
    """Load the event's restaurants.csv (name, address, cuisine, website, menu link)."""
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            row = {k.strip().lower().replace(" ", "_"): (v or "").strip() for k, v in row.items() if k}
            name = row.get("name")
            if not name:
                continue
            addr = row.get("address", "")
            m = re.search(r"([A-Za-z .]+),\s*([A-Z]{2})\s*(\d{5})", addr)
            city, state, zipc = (m.group(1).split(",")[-1].strip(), m.group(2), m.group(3)) if m else ("Dallas", "TX", "")
            street = addr.split(",")[0] if "," in addr else addr
            cuisine = row.get("cuisine", "Restaurant")
            menu_items = [s.strip() for s in re.split(r"[;,]", row.get("menu", "")) if s.strip()]
            out[slug(name)] = {
                "name": name, "cuisine": cuisine, "cuisine_short": cuisine.split("(")[0].strip(),
                "address": street, "city": city, "state": state, "zip": zipc,
                "lat": float(row.get("lat") or 32.9857), "lng": float(row.get("lng") or -96.7502),
                "phone": row.get("phone", ""), "website": row.get("website", ""),
                "menu_link": row.get("menu_link", row.get("menu_url", "")),
                "nearby": [s.strip() for s in row.get("nearby", "Dallas;UTD").split(";") if s.strip()],
                "landmark": row.get("landmark", "UT Dallas"),
                "features": [s.strip() for s in re.split(r"[;,]", row.get("features", "")) if s.strip()],
                "hours": {"open": row.get("open", "11:00"), "close": row.get("close", "22:00"), "days": "Mo-Su"},
                "menu": [{"item": i.title(), "price": None, "desc": ""} for i in menu_items],
                "profile": {"categories": [f"{cuisine.split('(')[0].strip()} restaurant"], "description": "",
                            "photos": 0, "reviews": 0, "rating": 0.0, "posts_last_30d": 0, "review_keywords": []},
                "competitors": [],
            }
    return out


def load_competitors(path):
    """competitors.csv: name,categories,description,photos,reviews,rating,posts_last_30d,review_keywords,menu,open,close
    List fields are ;-separated."""
    comps = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            g = lambda k, d="": (row.get(k) or d).strip()
            comps.append({
                "name": g("name"), "categories": [c.strip() for c in g("categories").split(";") if c.strip()],
                "description": g("description"), "photos": int(g("photos", "0")), "reviews": int(g("reviews", "0")),
                "rating": float(g("rating", "0")), "posts_last_30d": int(g("posts_last_30d", "0")),
                "review_keywords": [c.strip() for c in g("review_keywords").split(";") if c.strip()],
                "menu": g("menu"), "hours": {"open": g("open", "11:00"), "close": g("close", "22:00")},
            })
    return comps


# --------------------------------------------------------------------------------------
# 1. Keyword engine
# --------------------------------------------------------------------------------------


def restaurant_brief(r):
    return {
        "name": r["name"], "cuisine": r["cuisine"],
        "address": f'{r["address"]}, {r["city"]}, {r["state"]} {r["zip"]}',
        "nearby": r["nearby"], "landmark": r["landmark"],
        "menu": ", ".join(m["item"] for m in r["menu"]),
        "features": ", ".join(r["features"]),
        "hours": f'{r["hours"]["open"]}-{r["hours"]["close"]}',
    }


def offline_keywords(r):
    city, near = r["city"], r["nearby"]
    cuisine = r["cuisine_short"]
    dishes = [m["item"] for m in r["menu"] if "buffet" not in m["item"].lower()]
    kws = []
    for i, d in enumerate(dishes[:3]):
        place = city if i != 2 else f"near {near[-1]}"
        kws.append((f"{d.lower()} {place}", "dish", f"High-intent search for a signature dish on the menu.", "high"))
    kws += [
        (f"{cuisine} restaurant {city}", "cuisine+area", "Core category search in the home city.", "high"),
        (f"{cuisine} lunch {near[0]}", "cuisine+area", f"Lunch traffic from {near[0]}, one city over.", "medium"),
        (f"{cuisine} food near {near[-1]}", "cuisine+area", f"Students and staff near {r['landmark']}.", "medium"),
    ]
    feats = [f.lower() for f in r["features"]]
    sig = r.get("signature") or dishes[0].split()[-1].lower()
    need_kws = []
    for f in feats:
        if "halal" in f:
            need_kws.append((f"halal {sig} near {near[-1]}", "Halal diners filter hard on this word."))
        elif "till" in f or "late" in f or "midnight" in f:
            need_kws.append((f"late night {cuisine} food", "Few places are open late; easy to win."))
        elif "buffet" in f:
            need_kws.append((f"{cuisine} lunch buffet {city}", "Buffet searchers are ready to visit now."))
        elif "vegan" in f or "vegetarian" in f:
            need_kws.append((f"vegan {sig} {city}", "Diet searches name exactly what they need."))
        elif "breakfast" in f:
            need_kws.append((f"breakfast tacos {city}", "Morning commute searches with high intent."))
        elif "patio" in f:
            need_kws.append((f"{cuisine} restaurant with patio {city}", "Seasonal need with few strong answers."))
        elif "family" in f or "takeout" in f:
            need_kws.append((f"{cuisine} takeout {city}", "Takeout searchers order within the hour."))
    need_kws.append((f"best {sig} near me", "Broad 'near me' search; AI answers quote 'best'."))
    for k, why in need_kws[:4]:
        kws.append((k, "need", why, "high"))
    kws += [(f"{sig} {city}", "dish", "Short signature-dish search.", "high"),
            (f"{cuisine} restaurant near me", "cuisine+area", "Mobile 'near me' searches rank by distance and profile.", "medium")]
    seen, out = set(), []
    for k, g, why, intent in kws:
        if k.lower() not in seen:
            seen.add(k.lower())
            out.append({"keyword": k, "group": g, "why": why, "intent": intent})
    return out[:10]


def generate_keywords(r, ai):
    if ai.on:
        prompt = f"""You are a local SEO expert. Restaurant: {json.dumps(restaurant_brief(r))}.
Step 1: suggest 20 search keywords real people in this area type into Google Maps or ask AI assistants for a restaurant like this.
Step 2: pick the best 10, split into groups "dish", "cuisine+area", "need" (3-4 each).
Prefer keywords the restaurant can realistically win (specific, local, matches the menu and features).
Return JSON: {{"candidates": [20 strings], "top10": [{{"keyword": str, "group": "dish"|"cuisine+area"|"need", "why": "one line", "intent": "high"|"medium"|"low"}}]}}"""
        data = ai.json(prompt)
        if data and isinstance(data.get("top10"), list) and len(data["top10"]) >= 6:
            kws = []
            for k in data["top10"][:10]:
                g = str(k.get("group", "need")).lower()
                g = next((x for x in GROUPS if x.split("+")[0] in g), "need")
                kws.append({"keyword": str(k.get("keyword", "")).strip(), "group": g,
                            "why": str(k.get("why", "")).strip(), "intent": str(k.get("intent", "medium")).lower()})
            return [k for k in kws if k["keyword"]], data.get("candidates", [])
    return offline_keywords(r), []


# --------------------------------------------------------------------------------------
# 2. Rankings (filled in by hand, or simulated for the demo)
# --------------------------------------------------------------------------------------

RANK_FIELDS = ["keyword", "group", "maps_rank", "on_page1", "ai_named", "top1", "top2", "top3"]
GRID_POINTS = [("C", 0, 0)] + [(f"{d}{mi}", mi, d) for mi in (1, 3, 5) for d in ("N", "E", "S", "W")]


def write_rank_template(path, keywords):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RANK_FIELDS)
        w.writeheader()
        for k in keywords:
            w.writerow({"keyword": k["keyword"], "group": k["group"]})


def yes(v):
    return str(v).strip().lower() in {"y", "yes", "true", "1", "x"}


def read_rankings(path):
    rows = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            rank = (row.get("maps_rank") or "").strip().lstrip("#")
            rows[row["keyword"].strip().lower()] = {
                "maps_rank": int(rank) if rank.isdigit() else None,
                "on_page1": yes(row.get("on_page1")),
                "ai_named": yes(row.get("ai_named")),
                "top3": [row.get(f"top{i}", "").strip() for i in (1, 2, 3) if (row.get(f"top{i}") or "").strip()],
            }
    return rows


def seeded(*parts):
    return random.Random(int(hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:8], 16))


def simulate_rankings(r, keywords):
    comps = [c["name"] for c in r["competitors"]] or ["Competitor A", "Competitor B", "Competitor C"]
    out = {}
    for k in keywords:
        rnd = seeded(r["name"], k["keyword"])
        rank = rnd.choice([None, None, 4, 5, 7, 9, 12, 2, 15, None])
        top3 = rnd.sample(comps, min(3, len(comps)))
        if rank and rank <= 3:
            top3.insert(rank - 1, r["name"])
            top3 = top3[:3]
        out[k["keyword"].lower()] = {"maps_rank": rank, "on_page1": rnd.random() < 0.3,
                                     "ai_named": rnd.random() < 0.25, "top3": top3}
    return out


def simulate_grid(r, keywords, rankings):
    grid = {}
    for k in keywords:
        base = rankings.get(k["keyword"].lower(), {}).get("maps_rank") or 21
        cells = {}
        for label, mi, _ in GRID_POINTS:
            rnd = seeded(r["name"], k["keyword"], label)
            v = base + mi * rnd.randint(1, 3) + rnd.randint(-1, 1)
            cells[label] = v if 1 <= v <= 20 else None
        grid[k["keyword"].lower()] = cells
    return grid


def write_grid_template(path, keywords):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["keyword"] + [p[0] for p in GRID_POINTS])
        for k in keywords:
            w.writerow([k["keyword"]] + [""] * len(GRID_POINTS))


def read_grid(path):
    grid = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cells = {}
            for label, _, _ in GRID_POINTS:
                v = (row.get(label) or "").strip().lstrip("#")
                cells[label] = int(v) if v.isdigit() else None
            grid[row["keyword"].strip().lower()] = cells
    return grid


# --------------------------------------------------------------------------------------
# 3. Gap analysis (deterministic: compares Google Business Profile fields)
# --------------------------------------------------------------------------------------

STOP = {"near", "me", "in", "the", "till", "until", "pm", "am", "hours", "late-night", "best", "food", "restaurant", "restaurants", "for", "with", "and", "open",
        "now", "place", "places", "spot", "good", "cheap", "around", "a", "of", "to"}


def terms_for(keyword, r):
    """Contiguous phrases left after dropping places, filler and meal-time words."""
    places = {p.lower() for p in [r["city"], *r["nearby"], r["landmark"], "dallas", "tx", "texas", "utd", "ut"]}
    drop = STOP | {t for p in places for t in p.split()} | {"late", "night", "lunch", "breakfast", "dinner"}
    phrases, cur = [], []
    for t in re.findall(r"[a-z]+", keyword.lower()):
        if t in drop:
            if cur:
                phrases.append(" ".join(cur))
            cur = []
        else:
            cur.append(t)
    if cur:
        phrases.append(" ".join(cur))
    return phrases


def to_min(hhmm):
    h, m = (hhmm or "00:00").split(":")[:2]
    h, m = int(h), int(m)
    return h * 60 + m + (24 * 60 if h < 5 else 0)  # closing at 02:00 means after midnight


def profile_text(p, menu_text):
    return " ".join([" ".join(p.get("categories", [])), p.get("description", ""), menu_text]).lower()


def gap_analysis(r, keywords, rankings):
    own = r["profile"]
    own_menu = " ".join(f'{m["item"]} {m["desc"]}' for m in r["menu"]).lower()
    own_prof = " ".join([" ".join(own["categories"]), own["description"]]).lower()
    own_reviews = " ".join(own["review_keywords"]).lower()
    comps = {c["name"]: c for c in r["competitors"]}
    results = []
    for k in keywords:
        rk = rankings.get(k["keyword"].lower(), {})
        leaders = [comps[n] for n in rk.get("top3", []) if n in comps]
        if not leaders:
            leaders = list(comps.values())[:3]
        gaps = []
        kw = k["keyword"].lower()

        for t in terms_for(kw, r):
            in_prof, in_menu = t in own_prof, t in own_menu
            leader_has = any(t in profile_text(c, c.get("menu", "")) for c in leaders)
            if not in_prof and not in_menu:
                cuisine = r["cuisine_short"].lower()
                if cuisine in t and cuisine not in own_prof + own_menu:
                    t = t.replace(cuisine, cuisine.replace(" ", "\0"))
                missing = [w.replace("\0", " ") for w in t.split() if w.replace("\0", " ") not in own_prof + own_menu]
                if missing:
                    gaps.append((5, f'No "{" ".join(missing)}" in profile or menu', "profile"))
                else:
                    gaps.append((3, f'"{t}" not in description', "profile"))
            elif k["group"] == "dish" and not in_prof:
                gaps.append((3, f'"{t}" on menu but not in description', "profile"))
            elif not in_prof and leader_has:
                gaps.append((4, f'"{t}" missing from categories and description', "profile"))
            if t not in own_reviews and any(t in " ".join(c["review_keywords"]).lower() for c in leaders):
                gaps.append((2, f'Reviews rarely mention "{t}"', "reviews"))

        if "late" in kw or "night" in kw:
            best = max(leaders, key=lambda c: to_min(c["hours"]["close"]))
            if to_min(r["hours"]["close"]) < to_min(best["hours"]["close"]):
                gaps.append((4, f'Closes {r["hours"]["close"]} vs {best["hours"]["close"]} for {best["name"]}', "hours"))
            elif "late" not in own_prof:
                gaps.append((3, "Late hours not mentioned in profile", "profile"))
        if "lunch" in kw and "lunch" not in own_prof + own_menu:
            gaps.append((4, "No lunch hours or lunch menu", "menu"))
        if "breakfast" in kw and to_min(r["hours"]["open"]) > to_min("09:00"):
            gaps.append((4, f'Opens {r["hours"]["open"]}, too late for breakfast', "hours"))

        top = leaders[0] if leaders else None
        if top:
            if own["photos"] < 0.5 * top["photos"]:
                gaps.append((3, f'{own["photos"]} photos vs {top["photos"]} for #1', "photos"))
            if own["reviews"] < 0.5 * top["reviews"]:
                gaps.append((3, f'{own["reviews"]} reviews vs {top["reviews"]} for #1', "reviews"))
            if own["rating"] and own["rating"] + 0.2 < top["rating"]:
                gaps.append((2, f'Rating {own["rating"]} vs {top["rating"]}', "reviews"))
            if own["posts_last_30d"] < top["posts_last_30d"]:
                gaps.append((1, f'{own["posts_last_30d"]} posts in 30 days vs {top["posts_last_30d"]}', "posts"))
        if not r["website"]:
            gaps.append((4, "No website", "website"))
        elif not rk.get("on_page1"):
            gaps.append((2, "No web page for this keyword", "website"))
        if not rk.get("ai_named"):
            gaps.append((1, "Not named by AI answers", "aeo"))

        gaps.sort(key=lambda g: -g[0])
        results.append({**k, **{"maps_rank": rk.get("maps_rank"), "on_page1": rk.get("on_page1", False),
                                "ai_named": rk.get("ai_named", False), "top3": rk.get("top3", [])},
                        "gaps": [{"severity": s, "gap": g, "area": a} for s, g, a in gaps],
                        "biggest_gap": gaps[0][1] if gaps else "None"})
    return results


# --------------------------------------------------------------------------------------
# 4. Content generator
# --------------------------------------------------------------------------------------


def full_address(r):
    street = ", ".join(x for x in [r["address"], r["city"]] if x)
    return f'{street}, {r["state"]} {r["zip"]}'.strip()


def near_text(r):
    return f', near {r["landmark"]}' if r["landmark"] and r["landmark"] != r["city"] else ""


def offline_content(r, keywords, analysis):
    city, cuisine = r["city"], r["cuisine_short"]
    feats = ", ".join(r["features"])
    dishes = [m["item"] for m in r["menu"]]
    kw = [k["keyword"] for k in keywords]
    desc = (f'{r["name"]} serves {r["cuisine"]} food in {city}, {r["state"]}{near_text(r)}. '
            f'Known for {", ".join(dishes[:3])}. {feats.capitalize()}. '
            f'Open {r["hours"]["open"]}-{r["hours"]["close"]} daily for dine-in and takeout.')[:750]
    posts = [
        {"week": 1, "title": f"{dishes[0]} in {city}", "body": f"Our {dishes[0].lower()} is made fresh every day." + (f" Order at {r['phone']}." if r['phone'] else ""), "cta": "Order online"},
        {"week": 2, "title": f"{cuisine} lunch near {r['nearby'][0]}", "body": f"Lunch from {r['hours']['open']}. Quick service for {r['landmark']} and {r['nearby'][0]}.", "cta": "Call"},
        {"week": 3, "title": "What makes us different", "body": f"{feats.capitalize()}. Ask us anything about our menu.", "cta": "Learn more"},
        {"week": 4, "title": f"{dishes[1] if len(dishes) > 1 else dishes[0]} this week", "body": f"Try our {(dishes[1] if len(dishes) > 1 else dishes[0]).lower()}, open till {r['hours']['close']}.", "cta": "Order online"},
    ]
    menu = [{"item": m["item"],
             "description": f'{m["desc"]} {m["item"]} made the {r["cuisine"]} way in {city}'
                            + (f', {r["features"][0]}' if r["features"] else "") + "."} for m in r["menu"]]
    pages = []
    for g in GROUPS:
        gk = [k["keyword"] for k in keywords if k["group"] == g]
        if not gk:
            continue
        body = offline_page_body(r, gk, dishes, feats)
        pages.append({"group": g, "slug": slug(gk[0]), "title_tag": f"{gk[0].title()} | {r['name']}"[:60],
                      "meta_description": f"{gk[0].capitalize()} at {r['name']} in {city}. {feats.capitalize()}."[:155],
                      "h1": gk[0].title(), "body": body})
    faqs = [
        {"q": f"Where is {r['name']}?", "a": f"{full_address(r)}{near_text(r)}."},
        {"q": f"What are {r['name']}'s hours?", "a": f"{r['hours']['days']} {r['hours']['open']}-{r['hours']['close']}."},
        {"q": f"What is {r['name']} known for?", "a": f"{', '.join(dishes[:3])}."},
        {"q": f"Does {r['name']} offer {r['features'][0]}?", "a": f"Yes. {r['features'][0].capitalize()}."},
        {"q": f"How do I order from {r['name']}?", "a": f"Call {r['phone']} or visit {r['website'] or 'us in person'}."},
    ]
    photo_ideas = [f"{d}: close-up, natural light, plated as served" for d in dishes[:3]] + [
        "Storefront with the sign readable from the street",
        "Dining room during a busy service",
        f"Team at work in the kitchen{near_text(r).replace(', near', ' near')}",
    ]
    sms = (f"Hi, thanks for eating at {r['name']}! Would you share an honest review on Google? "
           f"It takes a minute and helps a small local business: [review link]. Reply STOP to opt out.")
    return {"description": desc, "posts": posts, "menu_descriptions": menu, "web_pages": pages,
            "faqs": faqs, "review_sms": sms, "photo_ideas": photo_ideas}


def offline_page_body(r, group_keywords, dishes, feats):
    city, name = r["city"], r["name"]
    hours = f"{r['hours']['days']} {r['hours']['open']}-{r['hours']['close']}"
    menu_lines = "\n".join(f"- {m['item']}" + (f": ${m['price']:.2f}" if m.get("price") else "") + (f". {m['desc']}" if m.get("desc") else "")
                           for m in r["menu"])
    kw = group_keywords[0]
    others = ", ".join(group_keywords[1:]) or kw
    paras = [
        f"{name} is a {r['cuisine']} restaurant at {full_address(r)}{near_text(r)}. If you are searching for {kw}, "
        f"this page has our menu, prices, hours and the fastest way to order.",
        f"Why people choose {name} for {kw}",
        f"Our kitchen cooks {', '.join(dishes[:3])} fresh every day. {feats.capitalize()}. Guests also find us when they search for "
        f"{others}. Every dish on this page is on our regular menu, so what you read here is what you get when you walk in.",
        "Menu and prices",
        menu_lines,
        "Hours and location",
        f"We are open {hours}. You will find us at {full_address(r)}. "
        + (f"We are close to {', '.join(r['nearby'])}, so it is an easy stop for lunch, dinner or takeout. " if r["nearby"] else "")
        + (f"Call {r['phone']} to order ahead or ask about the menu." if r["phone"] else ""),
        "Questions guests ask",
        f"Is {name} good for {kw}? Yes. {dishes[0]} is one of our most ordered dishes, and the full menu with prices is above. "
        f"Do you offer takeout? Yes, call ahead and your order will be ready when you arrive. "
        f"Where do I park? There is parking at the restaurant on {r['address'] or city}.",
        "Visit us",
        f"Stop by {name} in {city} for {kw}. "
        + (f"See the full menu at {r['menu_link']}. " if r["menu_link"] else "")
        + (f"Order online at {r['website']}." if r["website"] else "Walk in any time during opening hours."),
    ]
    return "\n\n".join(paras)


def generate_content(r, keywords, analysis, ai, lang="en"):
    fallback = offline_content(r, keywords, analysis)
    if not ai.on:
        return fallback
    gaps = [{"keyword": a["keyword"], "group": a["group"], "biggest_gap": a["biggest_gap"]} for a in analysis]
    prompt = f"""You are a local SEO + AEO copywriter for a restaurant. Use ONLY facts given; never invent awards, prices, or claims.
Restaurant: {json.dumps(restaurant_brief(r))}
Phone: {r['phone']}. Website: {r['website'] or 'none'}.
Menu with prices: {json.dumps(r['menu'])}
Target keywords and biggest gaps: {json.dumps(gaps)}
Write ready-to-paste content that closes these gaps, using keywords naturally (no stuffing).
Language: write every text value in {LANGS.get(lang, LANGS["en"])[0]}{"" if lang == "en" else " (native script)"}. Keep the restaurant name, street address, phone, URLs, prices and slug exactly as given, in English.
Return JSON:
{{"description": "Google Business Profile description, max 750 characters",
 "posts": [4 items {{"week": 1-4, "title": str, "body": "max 300 chars", "cta": "Order online|Call|Learn more|Book"}}],
 "menu_descriptions": [one per menu item {{"item": str, "description": "1-2 keyword-rich sentences"}}],
 "web_pages": [one per keyword group {{"group": str, "slug": str, "title_tag": "max 60 chars", "meta_description": "max 155 chars", "h1": str, "body": "300-500 words, plain text paragraphs, include address, hours and menu with prices"}}],
 "faqs": [5 items {{"q": str, "a": "short direct answer an AI assistant can quote"}}],
 "review_sms": "text message asking a real customer for an honest Google review; no incentives, no gating, under 300 chars, include [review link]",
 "photo_ideas": [6 short shot ideas for the Google Business Profile tied to the keywords]}}"""
    data = ai.json(prompt)
    if not isinstance(data, dict):
        return fallback
    for key, val in fallback.items():
        if not data.get(key):
            data[key] = val
    data["description"] = str(data["description"])[:750]
    data["faqs"] = data["faqs"][:5]
    data["posts"] = data["posts"][:4]
    return data


def schema_blocks(r, content):
    cuisines = [r["cuisine_short"]] + [p.strip(" )") for p in r["cuisine"].split("(")[1:]]
    if any("halal" in f.lower() for f in r["features"]):
        cuisines.append("Halal")
    restaurant = {
        "@context": "https://schema.org", "@type": "Restaurant", "name": r["name"],
        "servesCuisine": cuisines,
        "address": {"@type": "PostalAddress", "streetAddress": r["address"], "addressLocality": r["city"],
                    "addressRegion": r["state"], "postalCode": r["zip"], "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": r["lat"], "longitude": r["lng"]},
        "telephone": r["phone"],
        "openingHours": f'{r["hours"]["days"]} {r["hours"]["open"]}-{r["hours"]["close"]}',
        "acceptsReservations": "False",
    }
    if r["website"]:
        restaurant["url"] = r["website"]
    if r["menu_link"]:
        restaurant["menu"] = r["menu_link"]
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": f["q"],
                           "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in content["faqs"]]}
    return "\n".join(f'<script type="application/ld+json">\n{json.dumps(b, indent=2)}\n</script>' for b in (restaurant, faq))


# --------------------------------------------------------------------------------------
# 5. 30-day plan
# --------------------------------------------------------------------------------------


def thirty_day_plan(r, analysis, content):
    areas = {}
    for a in analysis:
        for g in a["gaps"]:
            areas.setdefault(g["area"], set()).add(g["gap"])
    own_cats = {c.lower() for c in r["profile"]["categories"]}
    comp_cats = sorted({c for comp in r["competitors"] for c in comp["categories"] if c.lower() not in own_cats})
    week1 = ["Paste the new Business Profile description",
             ("Add categories that fit: " + ", ".join(comp_cats[:6])) if comp_cats else "Check categories",
             "Paste keyword-rich menu descriptions into the Google menu editor",
             "Make name, address and phone identical on Google, website, Yelp and delivery apps"]
    if "hours" in areas:
        week1.append("Fix hours: " + "; ".join(sorted(areas["hours"])))
    return [
        {"days": "1-7", "tasks": week1 + ["Publish post 1"]},
        {"days": "8-14", "tasks": [f"Publish web page: /{p['slug']}" for p in content["web_pages"]]
         + ["Add Restaurant + FAQPage schema to the site <head>", "Validate in Google Rich Results Test", "Publish post 2"]},
        {"days": "15-21", "tasks": ["Send the review text to recent real customers (all of them, no filtering)",
                                    "Upload 20+ photos: dishes from the keyword list, storefront, interior",
                                    "Reply to every review", "Publish post 3"]},
        {"days": "22-30", "tasks": ["Re-check all 10 keywords in an incognito window",
                                    "Re-ask ChatGPT, Gemini and Perplexity each keyword question",
                                    "Re-run Page One Builder with the new rankings", "Publish post 4"]},
    ]


# --------------------------------------------------------------------------------------
# Report rendering
# --------------------------------------------------------------------------------------


def fmt_rank(v):
    return f"#{v}" if v else "not top 20"


def yn(v):
    return "Yes" if v else "No"


def render_markdown(r, analysis, content, schema, plan, sample_ranks, candidates):
    L = [f"# Page One Builder — {r['name']}", "",
         f"{r['cuisine']} · {r['address']}, {r['city']}, {r['state']} {r['zip']} · {r['phone']}", ""]
    if sample_ranks:
        L += ["> Rankings: sample data", ""]
    L += ["## 10 keywords", "", "| Keyword | Group | Intent | Why |", "|---|---|---|---|"]
    L += [f"| {a['keyword']} | {a['group']} | {a['intent']} | {a['why']} |" for a in analysis]
    L += ["", "## Where it stands", "", "| Keyword | Maps today | Page 1? | AI names it? | Top 3 | Biggest gap vs top 3 |",
          "|---|---|---|---|---|---|"]
    L += [f"| {a['keyword']} | {fmt_rank(a['maps_rank'])} | {yn(a['on_page1'])} | {yn(a['ai_named'])} | "
          f"{', '.join(a['top3'])} | {a['biggest_gap']} |" for a in analysis]
    L += ["", "## Gaps", ""]
    for a in analysis:
        L.append(f"**{a['keyword']}**")
        L += [f"- {g['gap']}" for g in a["gaps"][:5]]
        L.append("")
    L += ["## Business Profile description", "", content["description"], "", "## Weekly Google posts", ""]
    for p in content["posts"]:
        L += [f"**Week {p.get('week')}: {p.get('title')}** — {p.get('body')} _[{p.get('cta')}]_", ""]
    L += ["## Menu descriptions", ""]
    L += [f"- **{m['item']}**: {m['description']}" for m in content["menu_descriptions"]]
    L += ["", "## Web pages", ""]
    for p in content["web_pages"]:
        L += [f"### /{p.get('slug')} ({p.get('group')})", "", f"- Title: {p.get('title_tag')}",
              f"- Meta: {p.get('meta_description')}", f"- H1: {p.get('h1')}", "", p.get("body", ""), ""]
    L += ["## FAQ", ""]
    for f in content["faqs"]:
        L += [f"**{f['q']}**", f"{f['a']}", ""]
    L += ["## Photo ideas", ""] + [f"- {x}" for x in content.get("photo_ideas", [])] + [""]
    L += ["## Schema (paste into <head>)", "", "```html", schema, "```", "",
          "## Review request text", "", content["review_sms"], "", "## 30-day plan", ""]
    for w in plan:
        L.append(f"**Days {w['days']}**")
        L += [f"- [ ] {t}" for t in w["tasks"]]
        L.append("")
    if candidates:
        L += ["## All 20 candidates", "", ", ".join(candidates), ""]
    return "\n".join(L)


TIER_COLORS = {"top": "#6ee7b7", "mid": "#fcd34d", "low": "#fb7185"}


def rank_tier(v):
    return "top" if v and v <= 3 else "mid" if v and v <= 10 else "low"


def grid_svg(cells, label=""):
    size, c = 184, 92
    ring = {0: 0, 1: 27, 3: 54, 5: 81}
    dirs = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    parts = [f'<svg viewBox="0 0 {size} {size}" role="img" aria-label="Rank grid: {html.escape(label)}">',
             f'<line x1="{c}" y1="6" x2="{c}" y2="{size - 6}" class="axis"/>',
             f'<line x1="6" y1="{c}" x2="{size - 6}" y2="{c}" class="axis"/>']
    for mi in (1, 3, 5):
        parts.append(f'<circle cx="{c}" cy="{c}" r="{ring[mi]}" class="ring"/>')
    for name, mi, d in GRID_POINTS:
        dx, dy = dirs.get(d, (0, 0)) if mi else (0, 0)
        x, y = c + dx * ring[mi], c + dy * ring[mi]
        v = cells.get(name)
        col = TIER_COLORS[rank_tier(v)]
        parts.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1"/>'
                     f'<text x="{x}" y="{y + 3.5}" text-anchor="middle" fill="{col}">{v or "20+"}</text>')
    parts.append("</svg>")
    return "".join(parts)


REPORT_CSS = """
:root{
  --bg:#121212;--surface:#1a1a1a;--surface-2:#202020;--surface-3:#2a2a2a;
  --border:#262626;--border-2:#363636;
  --text:#f5f5f5;--dim:#a3a3a3;--meta:#737373;
  --lav:#d0b2ff;--cream:#ffeed8;--ember:#e8400d;
  --grad:radial-gradient(80% 110% at 55% 50%,var(--lav) 0%,var(--cream) 43%,var(--ember) 88%);
  --grad-line:linear-gradient(90deg,var(--lav),var(--cream) 50%,var(--ember));
  --top:#6ee7b7;--mid:#fcd34d;--low:#fb7185;
  --sans:-apple-system,BlinkMacSystemFont,"SF Pro Display","Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
  --ease:cubic-bezier(.16,1,.3,1);
  --r:24px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:96px}
body{margin:0;background:var(--bg);color:var(--text);font:400 16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
::selection{background:rgba(208,178,255,.35)}
a{color:inherit}
:focus-visible{outline:2px solid var(--lav);outline-offset:3px;border-radius:12px}

.noise{position:fixed;inset:0;pointer-events:none;z-index:50;opacity:.06;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.aura{position:absolute;left:50%;top:-180px;width:min(1100px,120vw);height:640px;transform:translateX(-50%);pointer-events:none;z-index:0;
  background:radial-gradient(50% 50% at 50% 50%,rgba(208,178,255,.16),rgba(255,238,216,.06) 45%,transparent 70%);filter:blur(20px)}

.top{position:relative;z-index:5;max-width:1240px;margin:0 auto;padding:28px 32px;display:flex;align-items:center;justify-content:space-between}
.logo{display:inline-flex;align-items:center;gap:12px;text-decoration:none;font:700 24px/1 var(--sans);letter-spacing:-.03em}
.logo-mark{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;font:900 15px/1 var(--sans);color:#121212;background:var(--grad);
  box-shadow:0 0 24px rgba(208,178,255,.35)}
.pillbtn{font:600 16px/1 var(--sans);color:var(--text);background:var(--surface-3);border:0;border-radius:999px;padding:16px 26px;cursor:pointer;
  transition:background-color .2s var(--ease),transform .12s var(--ease)}
@media (hover:hover){.pillbtn:hover{background:#333}}
.pillbtn:active{transform:scale(.97)}

main{position:relative;z-index:1;max-width:1240px;margin:0 auto;padding:0 32px 140px}
.hero{position:relative;text-align:center;padding:72px 0 56px;display:flex;flex-direction:column;align-items:center}
.badge{position:relative;display:inline-block;padding:6px 14px;border-radius:999px;font:700 13px/1 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--cream);
  background:linear-gradient(#121212,#121212) padding-box,var(--grad-line) border-box;border:1.5px solid transparent}
h1{font:900 clamp(48px,8.6vw,124px)/.95 var(--sans);letter-spacing:-.035em;text-transform:uppercase;margin:28px 0 26px;max-width:16ch;text-wrap:balance}
h1 em,h2 em{font-style:italic;font-weight:900}
.glow{position:relative;display:inline-block;background:var(--grad);background-size:180% 180%;-webkit-background-clip:text;background-clip:text;color:transparent;
  animation:shimmer 9s ease-in-out infinite alternate;padding-right:.04em}
.glow::before{content:attr(data-text);position:absolute;inset:0;z-index:-1;background:inherit;background-size:inherit;-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:blur(14px);opacity:.75;animation:inherit}
@keyframes shimmer{0%{background-position:0% 30%}100%{background-position:100% 70%}}
.sub{font-size:clamp(16px,1.6vw,20px);color:var(--dim);margin:0;max-width:52ch;line-height:1.55;text-wrap:balance}
.chip{display:inline-flex;align-items:center;gap:8px;font:600 12px/1 var(--sans);letter-spacing:.05em;text-transform:uppercase;
  padding:8px 14px;border-radius:999px;background:var(--surface-2);color:var(--dim);margin-top:18px}
.chip.warn{color:var(--mid);background:rgba(252,211,77,.08)}
.chip.warn::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--mid)}
.cta-main{margin-top:34px;display:inline-flex;align-items:center;gap:10px;text-decoration:none;font:600 20px/1 var(--sans);color:#09090b;
  padding:22px 40px;border-radius:999px;background:linear-gradient(to top,#cfdef6 20%,#fafafa 80%);
  box-shadow:inset 0 -2px 0 rgba(0,0,0,.06),0 10px 40px -10px rgba(207,222,246,.35);transition:transform .2s var(--ease),box-shadow .3s var(--ease)}
.cta-main span{transition:transform .25s var(--ease)}
@media (hover:hover){.cta-main:hover{transform:translateY(-2px);box-shadow:inset 0 -2px 0 rgba(0,0,0,.06),0 16px 50px -10px rgba(207,222,246,.5)}.cta-main:hover span{transform:translateX(4px)}}
.cta-main:active{transform:scale(.98)}

.tabs-wrap{position:sticky;top:14px;z-index:20;display:flex;justify-content:center;margin:8px 0 40px}
.tabs{display:flex;gap:4px;padding:6px;border-radius:999px;background:rgba(26,26,26,.82);border:1px solid var(--border);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);
  max-width:100%;overflow-x:auto;scrollbar-width:none}
.tabs a{font:500 16px/1 var(--sans);color:var(--dim);text-decoration:none;padding:13px 22px;border-radius:999px;white-space:nowrap;
  transition:color .2s var(--ease),background-color .25s var(--ease)}
@media (hover:hover){.tabs a:hover{color:var(--text)}}
.tabs a.on{color:var(--text);background:var(--surface-3)}

.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.stat{padding:26px 26px 24px;border-radius:var(--r);background:var(--surface);border:1px solid var(--border)}
.stat .k{font:600 13px/1 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--meta)}
.stat .v{font:900 clamp(40px,4.6vw,60px)/1 var(--sans);letter-spacing:-.04em;margin-top:18px;font-variant-numeric:tabular-nums}
.stat .v small{font:500 15px/1 var(--sans);color:var(--meta);letter-spacing:0;margin-left:8px}
.bar{height:6px;border-radius:6px;background:var(--surface-3);margin-top:20px;overflow:hidden}
.bar i{display:block;height:100%;border-radius:6px;background:var(--grad-line);transform-origin:left;transform:scaleX(var(--p,0));transition:transform 1.4s var(--ease) .3s}
.reveal:not(.in) .bar i{transform:scaleX(0)}

section{padding:120px 0 0}
.sh{display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:36px;flex-wrap:wrap}
.eyebrow{display:inline-block;font:700 13px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--meta)}
.eyebrow b{color:var(--cream);font-weight:700;margin-right:10px}
h2{font:900 clamp(40px,5.6vw,76px)/.95 var(--sans);letter-spacing:-.035em;text-transform:uppercase;margin:14px 0 0}
h3{font:700 19px/1.3 var(--sans);letter-spacing:-.015em;margin:0}
.card{position:relative;border-radius:var(--r);background:var(--surface);border:1px solid var(--border);padding:28px;
  transition:transform .35s var(--ease),border-color .3s var(--ease),background-color .3s var(--ease)}
@media (hover:hover){.card.hov:hover{transform:translateY(-3px);border-color:var(--border-2);background:#1d1d1d}}
.label{font:700 12px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--meta)}

.groups{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.groups .card{display:flex;flex-direction:column;gap:16px}
.gh{display:flex;justify-content:space-between;align-items:center;gap:12px}
.count{font:900 34px/1 var(--sans);letter-spacing:-.04em;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.kw{padding:16px 0 0;border-top:1px solid var(--border)}
.kw b{display:block;font:700 17px/1.35 var(--sans);letter-spacing:-.01em}
.kw p{margin:6px 0 0;color:var(--dim);font-size:14.5px;line-height:1.5}
.intent{font:700 10.5px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;padding:5px 9px;border-radius:999px;margin-left:8px;vertical-align:3px}
.intent.high{color:#121212;background:var(--grad-line)}
.intent.medium{color:var(--dim);background:var(--surface-3)}
.intent.low{color:var(--meta);background:var(--surface-2)}

.tablewrap{border-radius:var(--r);overflow:auto;background:var(--surface);border:1px solid var(--border)}
table{border-collapse:collapse;width:100%;min-width:880px}
th{font:700 12px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--meta);text-align:left;white-space:nowrap;padding:20px 22px;border-bottom:1px solid var(--border)}
td{padding:18px 22px;border-bottom:1px solid var(--border);vertical-align:top;font-size:15px}
tr:last-child td{border-bottom:0}
@media (hover:hover){tbody tr{transition:background-color .2s var(--ease)}tbody tr:hover{background:var(--surface-2)}}
td.kwc{font-weight:700}
td.top3{color:var(--dim);font-size:14px}
.rank{display:inline-block;white-space:nowrap;min-width:64px;text-align:center;font:600 13px/1 var(--mono);padding:9px 12px;border-radius:999px}
.rank.top{color:#052e1c;background:var(--top)}
.rank.mid{color:var(--mid);background:rgba(252,211,77,.1)}
.rank.low{color:var(--low);background:rgba(251,113,133,.1)}
.yn{display:inline-flex;align-items:center;gap:8px;font:600 14px/1 var(--sans);color:var(--meta)}
.yn::before{content:"";width:9px;height:9px;border-radius:50%;background:var(--surface-3)}
.yn.y{color:var(--text)}.yn.y::before{background:var(--top);box-shadow:0 0 12px rgba(110,231,183,.7)}

.legend{display:flex;gap:18px;font:600 14px/1 var(--sans);color:var(--dim)}
.legend span{display:inline-flex;align-items:center;gap:8px}
.legend i{width:10px;height:10px;border-radius:50%}
.grids{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}
.grids .card{padding:18px 18px 20px;text-align:center}
.grids svg{width:100%;height:auto;display:block}
.grids svg .ring{fill:none;stroke:#2e2e2e;stroke-dasharray:2 5}
.grids svg .axis{stroke:#242424}
.grids svg text{font:700 9.5px var(--mono)}
.grids .cap{font:600 14px/1.35 var(--sans);color:var(--dim);margin-top:10px}

.gapgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.gapgrid ul{list-style:none;margin:20px 0 0;padding:0;display:flex;flex-direction:column;gap:12px}
.gapgrid li{display:grid;grid-template-columns:52px 1fr;gap:14px;align-items:center;font-size:15px;color:var(--dim)}
.gapgrid li:first-child{color:var(--text);font-weight:600}
.sev{display:flex;gap:3px}
.sev i{height:8px;flex:1;border-radius:4px;background:var(--surface-3)}
.sev.s5 i,.sev.s4 i:nth-child(-n+4){background:var(--ember)}
.sev.s3 i:nth-child(-n+3){background:var(--cream)}
.sev.s2 i:nth-child(-n+2),.sev.s1 i:nth-child(-n+1){background:var(--lav)}

.bento{display:grid;grid-template-columns:repeat(6,1fr);gap:16px}
.span-6{grid-column:span 6}.span-4{grid-column:span 4}.span-3{grid-column:span 3}.span-2{grid-column:span 2}
.ctop{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:18px}
.copy{font:600 14px/1 var(--sans);color:var(--text);background:var(--surface-3);border:0;border-radius:999px;padding:11px 18px;cursor:pointer;
  transition:background-color .2s var(--ease),color .2s var(--ease),transform .12s var(--ease)}
@media (hover:hover){.copy:hover{background:#333}}
.copy:active{transform:scale(.96)}
.copy.done{color:#121212;background:var(--grad-line)}
.prose{color:var(--text);font-size:17px;line-height:1.7;margin:0;white-space:pre-wrap}
.prose.dim{color:var(--dim);font-size:15px}
.meta{font:500 13px/1 var(--mono);color:var(--meta)}
.post .wk{font:900 13px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;background:var(--grad-line);-webkit-background-clip:text;background-clip:text;color:transparent}
.post h3{margin:4px 0 10px;font-size:22px}
.post .cta{display:inline-block;margin-top:18px;font:600 13px/1 var(--sans);padding:10px 16px;border-radius:999px;color:#09090b;background:linear-gradient(to top,#cfdef6 20%,#fafafa 80%)}
.menu{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,1fr);gap:0 32px}
.menu li{padding:16px 0;border-top:1px solid var(--border);font-size:15px;color:var(--dim)}
.menu li b{display:block;color:var(--text);font-weight:700;margin-bottom:4px}
.serp{border-radius:18px;padding:18px 20px;background:#fafafa;margin-bottom:16px}
.serp .u{font:400 13px/1.4 var(--sans);color:#4d5156}
.serp .t{font:400 20px/1.3 var(--sans);color:#1a0dab;margin:4px 0}
.serp .d{font-size:14px;color:#4d5156}
details{border-top:1px solid var(--border);padding-top:14px}
summary{cursor:pointer;font:600 14px/1 var(--sans);color:var(--dim);list-style:none;padding:6px 0}
summary::-webkit-details-marker{display:none}
summary::before{content:"+  ";color:var(--cream)}
details[open] summary::before{content:"\\2212  "}
details .prose{margin-top:10px}
.faq{display:grid;grid-template-columns:repeat(2,1fr);gap:0 32px}
.faq div{padding:18px 0;border-top:1px solid var(--border)}
.faq b{font-weight:700;display:block;margin-bottom:6px;font-size:16px}
.faq p{margin:0;color:var(--dim);font-size:15px}
.sms{max-width:440px;padding:16px 18px;border-radius:22px 22px 22px 6px;background:#2f6bf6;color:#fff;font-size:16px;line-height:1.5}

.term{border-radius:var(--r);background:#0c0c0c;border:1px solid var(--border);overflow:hidden}
.term .chrome{display:flex;align-items:center;gap:8px;padding:14px 18px;border-bottom:1px solid var(--border)}
.term .chrome i{width:12px;height:12px;border-radius:50%}
.term .chrome i:nth-child(1){background:#ff5f57}.term .chrome i:nth-child(2){background:#febc2e}.term .chrome i:nth-child(3){background:#28c840}
.term .chrome .meta{margin-left:10px;flex:1}
.term pre{margin:0;padding:24px;overflow:auto;max-height:480px;font:400 13px/1.7 var(--mono);color:#d4d4d4}

.plan{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.plan .days{font:900 34px/1 var(--sans);letter-spacing:-.035em;text-transform:uppercase;margin:12px 0 18px}
.plan label{display:grid;grid-template-columns:20px 1fr;gap:12px;padding:11px 0;border-top:1px solid var(--border);font-size:14.5px;color:var(--dim);cursor:pointer;line-height:1.45}
.plan input{appearance:none;width:20px;height:20px;margin:0;border-radius:7px;background:var(--surface-3);display:grid;place-content:center;cursor:pointer;
  transition:background-color .2s var(--ease),transform .12s var(--ease)}
.plan input:active{transform:scale(.9)}
.plan input:checked{background:var(--grad-line)}
.plan input:checked::after{content:"";width:9px;height:5px;border:2.5px solid #121212;border-top:0;border-right:0;transform:translateY(-1px) rotate(-45deg)}
.plan input:checked + span{color:var(--meta);text-decoration:line-through}
.progress{font:900 40px/1 var(--sans);letter-spacing:-.04em;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}

footer{position:relative;z-index:1;max-width:1240px;margin:0 auto;padding:36px 32px 56px;border-top:1px solid var(--border);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
footer .logo{font-size:18px}footer .logo-mark{width:28px;height:28px;font-size:11px;border-radius:9px}

.reveal{opacity:0;transform:translateY(18px);transition:opacity .8s var(--ease),transform .8s var(--ease);transition-delay:var(--d,0ms)}
.reveal.in{opacity:1;transform:none}

@media (max-width:1000px){
  .stats{grid-template-columns:repeat(2,1fr)}
  .groups,.gapgrid,.plan,.faq{grid-template-columns:1fr}
  .span-4,.span-3,.span-2{grid-column:span 6}
  .menu{grid-template-columns:1fr}
}
@media (max-width:767px){
  .top{padding:20px 16px}
  main{padding:0 16px 100px}
  .hero{padding-top:40px}
  .tabs a{padding:11px 15px;font-size:15px}
  .cta-main{font-size:18px;padding:18px 32px}
  .card{padding:22px}
}
@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  .glow,.glow::before{animation:none}
  .reveal{transform:none;transition:opacity .3s linear}
  .bar i{transition:none}
}
@media print{
  :root{--bg:#fff;--surface:#fff;--surface-2:#f4f4f5;--surface-3:#e4e4e7;--border:#e4e4e7;--border-2:#d4d4d8;--text:#111;--dim:#3f3f46;--meta:#71717a}
  body{background:#fff}
  .tabs-wrap,.noise,.aura,.copy,.pillbtn,.cta-main{display:none!important}
  .reveal{opacity:1!important;transform:none!important}
  .glow::before{display:none}
  .hero{padding:0 0 24px}
  section{padding-top:36px;break-inside:avoid-page}
  .term{background:#fff}.term pre{max-height:none;color:#111}
}
"""

REPORT_JS = """
(() => {
  const els = document.querySelectorAll('.reveal');
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  els.forEach((el) => io.observe(el));

  const tabs = new Map([...document.querySelectorAll('.tabs a')].map((a) => [a.getAttribute('href').slice(1), a]));
  const spy = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      tabs.forEach((a) => a.classList.remove('on'));
      const a = tabs.get(e.target.id);
      if (a) {
        a.classList.add('on');
        const bar = a.parentElement;
        bar.scrollTo({ left: a.offsetLeft - (bar.clientWidth - a.offsetWidth) / 2, behavior: 'smooth' });
      }
    }
  }, { rootMargin: '-40% 0px -55% 0px' });
  tabs.forEach((_, id) => { const s = document.getElementById(id); if (s) spy.observe(s); });

  document.querySelectorAll('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const src = document.getElementById(btn.dataset.copy);
      const text = src.tagName === 'TEXTAREA' ? src.value : src.innerText;
      try { await navigator.clipboard.writeText(text); } catch {
        const t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select();
        document.execCommand('copy'); t.remove();
      }
      const label = btn.textContent; btn.textContent = 'Copied'; btn.classList.add('done');
      setTimeout(() => { btn.textContent = label; btn.classList.remove('done'); }, 1400);
    });
  });

  const boxes = [...document.querySelectorAll('.plan input')];
  const key = 'p1b:' + document.title;
  const saved = JSON.parse(localStorage.getItem(key) || '[]');
  const out = document.getElementById('plan-progress');
  const sync = () => {
    if (!out) return;
    const done = boxes.filter((b) => b.checked).length;
    out.textContent = done + '/' + boxes.length;
    localStorage.setItem(key, JSON.stringify(boxes.map((b) => b.checked)));
  };
  boxes.forEach((b, i) => { b.checked = !!saved[i]; b.addEventListener('change', sync); });
  sync();
})();
"""


MOTION_CSS = """
.curtain{position:fixed;inset:0;z-index:100;pointer-events:none}
.curtain i{position:absolute;inset:0;transform-origin:50% 0;animation:curtain-out .95s cubic-bezier(.76,0,.24,1) forwards}
.curtain i:first-child{background:var(--grad);animation-delay:.14s}
.curtain i:nth-child(2){background:#0b0b0b}
@keyframes curtain-out{from{transform:scaleY(1)}to{transform:scaleY(0);visibility:hidden}}
.curtain.cover{pointer-events:auto}
.curtain.cover i{transform-origin:50% 100%;animation:curtain-in .75s cubic-bezier(.76,0,.24,1) forwards}
.curtain.cover i:first-child{animation-delay:0s}
.curtain.cover i:nth-child(2){animation-delay:.12s}
@keyframes curtain-in{from{transform:scaleY(0)}to{transform:scaleY(1)}}
.curtain .msg{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;opacity:0;transition:opacity .4s ease .7s}
.curtain.cover .msg{opacity:1}
.curtain .msg span{font:900 clamp(32px,6vw,84px)/1 var(--sans);text-transform:uppercase;letter-spacing:-.035em;
  background:var(--grad);background-size:180% 180%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shimmer 3s ease-in-out infinite alternate}
.curtain .msg b{display:block;width:min(320px,60vw);height:4px;border-radius:4px;background:#222;overflow:hidden;position:relative}
.curtain .msg b::after{content:"";position:absolute;inset:0;width:40%;border-radius:4px;background:var(--grad-line);animation:loadbar 1.3s cubic-bezier(.65,0,.35,1) infinite}
@keyframes loadbar{from{transform:translateX(-100%)}to{transform:translateX(250%)}}

.w{display:inline-block;opacity:0;transform:translateY(.45em) rotate(3deg);filter:blur(10px);
  transition:opacity .9s var(--ease),transform .9s var(--ease),filter .9s var(--ease);transition-delay:calc(var(--i,0) * 90ms + 120ms)}
.in .w{opacity:1;transform:none;filter:blur(0)}

.card{isolation:isolate}
.card::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;z-index:-1;transition:opacity .35s var(--ease);
  background:radial-gradient(460px circle at var(--mx,50%) var(--my,50%),rgba(208,178,255,.10),rgba(255,238,216,.04) 35%,transparent 65%)}
@media (hover:hover){.card:hover::after{opacity:1}}
[data-magnetic]{transition:transform .35s var(--ease)}
a.pillbtn{text-decoration:none;display:inline-block}

@media (prefers-reduced-motion:reduce){
  .curtain i{animation:none;transform:scaleY(0)}
  .curtain.cover i{animation:none;transform:scaleY(1)}
  .w{transform:none;filter:none;transition:opacity .3s linear}
}
@media print{.curtain{display:none}.w{opacity:1!important;transform:none!important;filter:none!important}}
"""

MOTION_JS = """
(() => {
  const curtain = document.querySelector('.curtain');
  const cover = (msg) => {
    if (!curtain) return;
    if (msg) curtain.querySelector('.msg span').textContent = msg;
    curtain.classList.add('cover');
  };
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[data-transition]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    cover(a.dataset.msg);
    setTimeout(() => { location.href = a.href; }, 780);
  });
  document.querySelectorAll('form[data-transition]').forEach((f) =>
    f.addEventListener('submit', () => cover(f.dataset.msg)));
  window.addEventListener('pageshow', (e) => { if (e.persisted && curtain) curtain.classList.remove('cover'); });

  const fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  if (fine) document.addEventListener('pointermove', (e) => {
    const c = e.target.closest && e.target.closest('.card');
    if (!c) return;
    const b = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - b.left) + 'px');
    c.style.setProperty('--my', (e.clientY - b.top) + 'px');
  }, { passive: true });
  if (fine && !still) document.querySelectorAll('[data-magnetic]').forEach((el) => {
    el.addEventListener('pointermove', (e) => {
      const b = el.getBoundingClientRect();
      el.style.transform = `translate(${(e.clientX - b.left - b.width / 2) * 0.22}px, ${(e.clientY - b.top - b.height / 2) * 0.32}px)`;
    });
    el.addEventListener('pointerleave', () => { el.style.transform = ''; });
  });
})();
"""

REPORT_CSS += MOTION_CSS
REPORT_JS += MOTION_JS
CURTAIN = ('<div class=curtain aria-hidden=true><i></i><i></i><div class=msg>'
           '<span>Page One</span><b></b><small style="font:600 13px/1.4 var(--sans);color:#a3a3a3;letter-spacing:.04em;'
           'text-transform:uppercase;margin-top:8px">Usually under a minute</small></div></div>')


def render_html(md_title, r, analysis, content, schema, plan, grid, sample_ranks, lang="en"):
    e = lambda s: html.escape(str(s if s is not None else ""))
    t = ui(lang)
    n = len(analysis) or 1
    ranks = sorted(a["maps_rank"] for a in analysis if a["maps_rank"])
    in_top3 = sum(1 for a in analysis if a["maps_rank"] and a["maps_rank"] <= 3)
    on_p1 = sum(1 for a in analysis if a["on_page1"])
    ai_named = sum(1 for a in analysis if a["ai_named"])
    median = ranks[len(ranks) // 2] if ranks else None
    in_top20 = len(ranks)

    def headline(text, tag="h2"):
        words = str(text).split()
        parts = []
        for i, w in enumerate(words):
            inner = e(w)
            if i == len(words) - 1:
                inner = f'<span class=glow data-text="{e(w)}">{e(w)}</span>'
            elif tag == "h1" and len(words) >= 3 and i >= 1:
                inner = f"<em>{e(w)}</em>"
            parts.append(f'<span class=w style="--i:{i}">{inner}</span>')
        return f"<{tag}>{' '.join(parts)}</{tag}>"

    def stat(k, v, total, p):
        return (f'<div class="stat reveal" style="--d:{stat.i * 70}ms"><div class=k>{k}</div>'
                f'<div class=v>{v}<small>{total}</small></div><div class=bar><i style="--p:{p:.3f}"></i></div></div>')
    stat.i = 0
    stats = []
    for args in (("Maps top 3", in_top3, f"/ {n}", in_top3 / n),
                 ("Median Maps rank", f"#{median}" if median else "—", f"{in_top20} in top 20", in_top20 / n),
                 ("Google page 1", on_p1, f"/ {n}", on_p1 / n),
                 ("Named by AI", ai_named, f"/ {n}", ai_named / n)):
        stats.append(stat(*args))
        stat.i += 1

    group_cards = []
    for gi, g in enumerate(GROUPS):
        items = [a for a in analysis if a["group"] == g]
        if not items:
            continue
        kws = "".join(f'<div class=kw><b>{e(a["keyword"])}<span class="intent {e(a["intent"])}">{e(a["intent"])}</span></b>'
                      f'<p>{e(a["why"])}</p></div>' for a in items)
        group_cards.append(f'<div class="card hov reveal" style="--d:{gi * 80}ms"><div class=gh><span class=label>{e(g)}</span>'
                           f'<span class=count>{len(items):02d}</span></div>{kws}</div>')

    rows = "".join(
        f'<tr><td class=kwc>{e(a["keyword"])}</td>'
        f'<td><span class="rank {rank_tier(a["maps_rank"])}">{e(fmt_rank(a["maps_rank"]))}</span></td>'
        f'<td><span class="yn{" y" if a["on_page1"] else ""}">{yn(a["on_page1"])}</span></td>'
        f'<td><span class="yn{" y" if a["ai_named"] else ""}">{yn(a["ai_named"])}</span></td>'
        f'<td class=top3>{e(", ".join(a["top3"]))}</td><td class=gap>{e(a["biggest_gap"])}</td></tr>'
        for a in analysis)

    grid_html = ""
    if grid:
        cells = "".join(f'<div class="card reveal" style="--d:{(i % 5) * 60}ms">'
                        f'{grid_svg(grid.get(a["keyword"].lower(), {}), a["keyword"])}<div class=cap>{e(a["keyword"])}</div></div>'
                        for i, a in enumerate(analysis))
        grid_html = f"""<section id=grid><div class="sh reveal"><div><span class=eyebrow><b>03</b>Center, 1, 3, 5 mi</span>{headline(t['grid'])}</div><div class=legend><span><i style="background:var(--top)"></i>1–3</span>
<span><i style="background:var(--mid)"></i>4–10</span><span><i style="background:var(--low)"></i>11+</span></div></div>
<div class=grids>{cells}</div></section>"""

    gap_cards = "".join(
        f'<div class="card hov reveal" style="--d:{(i % 2) * 80}ms"><div class=gh><h3>{e(a["keyword"])}</h3>'
        f'<span class="rank {rank_tier(a["maps_rank"])}">{e(fmt_rank(a["maps_rank"]))}</span></div><ul>'
        + "".join(f'<li><span class="sev s{g["severity"]}">{"<i></i>" * 5}</span><span>{e(g["gap"])}</span></li>'
                  for g in a["gaps"][:5]) + "</ul></div>"
        for i, a in enumerate(analysis))

    def copy_btn(target):
        return f'<button class=copy type=button data-copy="{target}">{e(t["copy"])}</button>'

    desc = str(content["description"])
    posts = "".join(
        f'<div class="card post hov reveal span-3" style="--d:{(i % 2) * 80}ms"><div class=ctop><span class=wk>{e(t["week"])} {e(p.get("week"))}</span>'
        f'{copy_btn(f"post-{i}")}</div><div id="post-{i}"><h3>{e(p.get("title"))}</h3><p class="prose dim">{e(p.get("body"))}</p></div>'
        f'<span class=cta>{e(p.get("cta"))}</span></div>'
        for i, p in enumerate(content["posts"]))
    menu = "".join(f'<li><b>{e(m.get("item"))}</b>{e(m.get("description"))}</li>' for m in content["menu_descriptions"])
    pages = "".join(
        f'<div class="card reveal span-{6 if len(content["web_pages"]) == 1 else 3 if len(content["web_pages"]) == 2 else 2}" style="--d:{i * 80}ms">'
        f'<div class=ctop><span class=label>{e(p.get("group"))}</span>{copy_btn(f"page-{i}")}</div>'
        f'<div class=serp><div class=u>{e((r["website"] or "https://example.com").rstrip("/"))}/{e(p.get("slug"))}</div>'
        f'<div class=t>{e(p.get("title_tag"))}</div><div class=d>{e(p.get("meta_description"))}</div></div>'
        f'<details><summary>H1 + page body</summary><div id="page-{i}" class="prose dim">'
        f'Title: {e(p.get("title_tag"))}\nMeta: {e(p.get("meta_description"))}\nH1: {e(p.get("h1"))}\n\n{e(p.get("body"))}</div></details></div>'
        for i, p in enumerate(content["web_pages"]))
    faqs = "".join(f'<div><b>{e(f["q"])}</b><p>{e(f["a"])}</p></div>' for f in content["faqs"])
    faq_text = "\n\n".join(f'Q: {f["q"]}\nA: {f["a"]}' for f in content["faqs"])
    menu_text = "\n".join(f'{m.get("item")}: {m.get("description")}' for m in content["menu_descriptions"])

    plan_html = "".join(
        f'<div class="card reveal" style="--d:{i * 80}ms"><span class=label>Week {i + 1}</span><div class=days>Days {e(w["days"])}</div>'
        + "".join(f'<label><input type=checkbox><span>{e(t)}</span></label>' for t in w["tasks"]) + "</div>"
        for i, w in enumerate(plan))

    badge = '<span class="chip warn reveal" style="--d:200ms">Sample rankings</span>' if sample_ranks else ""
    loc = full_address(r)
    nav_links = [("keywords", t["keywords"]), ("standing", t["standing"])] + ([("grid", t["grid"])] if grid else []) + \
                [("gaps", t["gaps"]), ("content", t["content"]), ("schema", t["schema"]), ("plan", t["plan"])]
    photos = "".join(f"<li>{e(x)}</li>" for x in content.get("photo_ideas", []))
    photos_text = "\n".join(str(x) for x in content.get("photo_ideas", []))
    nav = "".join(f'<a href="#{k}">{v}</a>' for k, v in nav_links)
    sec = lambda i: f"{i:02d}"
    s_gaps, s_content, s_schema, s_plan = (4, 5, 6, 7) if grid else (3, 4, 5, 6)

    return f"""<!doctype html><html lang={lang}><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<meta name=color-scheme content=dark>
<title>{e(md_title)}</title>
<link rel=preconnect href="https://fonts.googleapis.com"><link rel=preconnect href="https://fonts.gstatic.com" crossorigin>
<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap">
<style>{REPORT_CSS}{MOTION_CSS}</style></head><body>
{CURTAIN}<div class=noise aria-hidden=true></div>
<header class=top><a class=logo href="#top"><span class=logo-mark>P1</span>pageone</a>
<button class=pillbtn type=button onclick="print()" data-magnetic>Export PDF</button></header>
<main>
<header class=hero id=top><div class=aura aria-hidden=true></div>
  <span class="badge reveal">Page One Builder · {e(r["city"])}, {e(r["state"])}</span>
  <div class=reveal style="--d:80ms">{headline(r["name"], "h1")}</div>
  <p class="sub reveal" style="--d:160ms">{e(r["cuisine"])} · {e(loc)} · {e(r["phone"])}</p>
  {badge}
  <a class="cta-main reveal" style="--d:240ms" href="#plan" data-magnetic>{e(t["plan_cta"])} <span aria-hidden=true>&rarr;</span></a>
</header>
<div class=tabs-wrap><nav class=tabs aria-label=Sections>{nav}</nav></div>
<div class=stats>{"".join(stats)}</div>

<section id=keywords><div class="sh reveal"><div><span class=eyebrow><b>01</b>{n} keywords</span>{headline(t['keywords'])}</div></div>
<div class=groups>{"".join(group_cards)}</div></section>

<section id=standing><div class="sh reveal"><div><span class=eyebrow><b>02</b>Maps · Google · AI</span>{headline(t['standing'])}</div></div>
<div class="tablewrap reveal"><table><thead><tr><th>Keyword</th><th>Maps</th><th>Page 1</th><th>AI names it</th><th>Top 3</th><th>Biggest gap vs top 3</th></tr></thead>
<tbody>{rows}</tbody></table></div></section>

{grid_html}

<section id=gaps><div class="sh reveal"><div><span class=eyebrow><b>{sec(s_gaps)}</b>vs top 3</span>{headline(t['gaps'])}</div></div>
<div class=gapgrid>{gap_cards}</div></section>

<section id=content><div class="sh reveal"><div><span class=eyebrow><b>{sec(s_content)}</b>Ready to paste</span>{headline(t['content'])}</div></div>
<div class=bento>
  <div class="card reveal span-4"><div class=ctop><span class=label>{e(t["profile"])}</span>
    <span style="display:flex;gap:10px;align-items:center"><span class=meta>{len(desc)}/750</span>{copy_btn("desc")}</span></div>
    <p id=desc class=prose>{e(desc)}</p></div>
  <div class="card reveal span-2" style="--d:80ms"><div class=ctop><span class=label>{e(t["review"])}</span>{copy_btn("sms")}</div>
    <div id=sms class=sms>{e(content["review_sms"])}</div></div>
  {posts}
  <div class="card reveal span-6"><div class=ctop><span class=label>{e(t["menu"])}</span>{copy_btn("menu-text")}</div>
    <ul class=menu>{menu}</ul><textarea id=menu-text hidden>{e(menu_text)}</textarea></div>
  {pages}
  <div class="card reveal span-6"><div class=ctop><span class=label>{e(t["faq"])}</span>{copy_btn("faq-text")}</div>
    <div class=faq>{faqs}</div><textarea id=faq-text hidden>{e(faq_text)}</textarea></div>
  <div class="card reveal span-6"><div class=ctop><span class=label>{e(t["photos"])}</span>{copy_btn("photo-text")}</div>
    <ul class=menu>{photos}</ul><textarea id=photo-text hidden>{e(photos_text)}</textarea></div>
</div></section>

<section id=schema><div class="sh reveal"><div><span class=eyebrow><b>{sec(s_schema)}</b>Restaurant + FAQPage</span>{headline(t['schema'])}</div></div>
<div class="term reveal"><div class=chrome><i></i><i></i><i></i><span class=meta>&lt;head&gt; · application/ld+json</span>{copy_btn("schema-code")}</div>
<pre id=schema-code>{e(schema)}</pre></div></section>

<section id=plan><div class="sh reveal"><div><span class=eyebrow><b>{sec(s_plan)}</b>30 days</span>{headline(t['plan'])}</div>
<span id=plan-progress class=progress></span></div>
<div class=plan>{plan_html}</div></section>
</main>
<footer><a class=logo href="#top"><span class=logo-mark>P1</span>pageone</a><span class=meta>{e(r["name"])} · {e(r["phone"])}</span></footer>
<script>{REPORT_JS}{MOTION_JS}</script>
</body></html>"""


# --------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------


def get_restaurants(args):
    data = dict(RESTAURANTS)
    if getattr(args, "csv", None):
        data.update(load_csv_restaurants(args.csv))
    return data


def pick(args):
    data = get_restaurants(args)
    if args.restaurant not in data:
        sys.exit(f"Unknown restaurant '{args.restaurant}'. Options: {', '.join(data)}")
    r = json.loads(json.dumps(data[args.restaurant]))
    if getattr(args, "competitors", None):
        r["competitors"] = load_competitors(args.competitors)
    return r


def keywords_for(r, ai, out, refresh=False):
    path = out / "keywords.json"
    if path.exists() and not refresh:
        data = json.loads(path.read_text())
        return data["keywords"], data.get("candidates", [])
    print("Generating keywords" + (f" with {ai.model}" if ai.on else " (offline)") + "...")
    kws, cands = generate_keywords(r, ai)
    path.write_text(json.dumps({"keywords": kws, "candidates": cands}, indent=2))
    return kws, cands


def cmd_list(args):
    for key, r in get_restaurants(args).items():
        print(f"{key:12} {r['name']} — {r['cuisine']}, {r['city']}")


def cmd_keywords(args):
    r, ai = pick(args), AI(args.offline)
    out = OUT_DIR / args.restaurant
    out.mkdir(parents=True, exist_ok=True)
    kws, _ = keywords_for(r, ai, out, refresh=True)
    for k in kws:
        print(f"  [{k['group']:12}] {k['keyword']:42} {k['intent']:6} {k['why']}")
    write_rank_template(out / "rankings.csv", kws)
    write_grid_template(out / "grid.csv", kws)
    print(f"\nFill in by hand: {out / 'rankings.csv'}")
    print(f"Optional rank grid: {out / 'grid.csv'}")


def build_report(r, key, ai, rankings_path=None, grid_path=None, refresh=False, sample_ranks=False, log=print, lang="en"):
    out = OUT_DIR / key
    out.mkdir(parents=True, exist_ok=True)
    kws, cands = keywords_for(r, ai, out, refresh=refresh)

    sample = sample_ranks or not rankings_path
    rankings = read_rankings(rankings_path) if rankings_path else simulate_rankings(r, kws)
    if grid_path:
        grid = read_grid(grid_path)
    elif sample:
        grid = simulate_grid(r, kws, rankings)
    else:
        grid = None

    log("Analyzing gaps...")
    analysis = gap_analysis(r, kws, rankings)
    log("Generating content" + (f" with {ai.model}" if ai.on else " (offline)") + "...")
    content = generate_content(r, kws, analysis, ai, lang)
    schema = schema_blocks(r, content)
    plan = thirty_day_plan(r, analysis, content)

    title = f"Page One Builder — {r['name']}"
    (out / "report.md").write_text(render_markdown(r, analysis, content, schema, plan, sample, cands))
    (out / "report.html").write_text(render_html(title, r, analysis, content, schema, plan, grid, sample, lang))
    (out / "restaurant.json").write_text(json.dumps({"restaurant": r, "lang": lang}, indent=2, ensure_ascii=False))
    (out / "schema.html").write_text(schema)
    (out / "content.json").write_text(json.dumps({"lang": lang, "analysis": analysis, "content": content, "plan": plan}, indent=2, ensure_ascii=False))
    return out, analysis


def cmd_build(args):
    r, ai = pick(args), AI(args.offline)
    out, analysis = build_report(r, args.restaurant, ai, args.rankings, args.grid, args.refresh, args.sample_ranks, lang=args.lang)
    print(f"\n{'Keyword':42} {'Maps':>10}  Page1  AI   Biggest gap")
    for a in analysis:
        print(f"{a['keyword'][:42]:42} {fmt_rank(a['maps_rank']):>10}  {yn(a['on_page1']):5}  {yn(a['ai_named']):4} {a['biggest_gap']}")
    print(f"\nReport: {out / 'report.html'}")
    if args.open:
        import webbrowser
        webbrowser.open((out / "report.html").resolve().as_uri())


INTRO_CSS = """
.hero.intro{padding-bottom:40px}
.seg{display:inline-flex;gap:4px;padding:6px;margin-top:40px;border-radius:999px;background:var(--surface);border:1px solid var(--border)}
.seg button{font:600 17px/1 var(--sans);color:var(--dim);background:transparent;border:0;border-radius:999px;padding:16px 28px;cursor:pointer;
  transition:color .2s var(--ease),background-color .25s var(--ease)}
.seg button[aria-selected=true]{color:#09090b;background:linear-gradient(to top,#cfdef6 20%,#fafafa 80%)}
@media (hover:hover){.seg button[aria-selected=false]:hover{color:var(--text)}}
.pane{padding:24px 0 0}
.pane[hidden]{display:none}
.samples{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.samples form{display:contents}
.pick{appearance:none;font:inherit;color:inherit;text-align:left;width:100%;cursor:pointer;display:flex;flex-direction:column;gap:14px;min-height:260px}
.pick .label{color:var(--cream)}
.pick h3{font:900 32px/1 var(--sans);letter-spacing:-.035em;text-transform:uppercase;margin-top:auto}
.pick .row{display:flex;justify-content:space-between;align-items:center;color:var(--dim);font-size:15px}
.pick .arrow{width:46px;height:46px;border-radius:50%;display:grid;place-items:center;background:var(--surface-3);color:var(--text);font-size:20px;
  transition:transform .35s var(--ease),background-color .3s var(--ease),color .3s var(--ease)}
@media (hover:hover){.pick:hover .arrow{transform:rotate(-45deg);background:var(--grad-line);color:#121212}}
.pick:focus-visible{outline:2px solid var(--lav);outline-offset:3px}
.form{padding:36px}
.fs{border:0;margin:0;padding:0 0 30px;display:grid;grid-template-columns:repeat(6,1fr);gap:16px}
.fs + .fs{padding-top:30px;border-top:1px solid var(--border)}
.fs legend{grid-column:1/-1;float:left;width:100%;padding:0;margin-bottom:18px;font:900 22px/1 var(--sans);letter-spacing:-.02em;text-transform:uppercase}
.fs legend small{font:600 12px/1 var(--sans);letter-spacing:.08em;color:var(--meta);margin-left:10px}
.f{display:flex;flex-direction:column;gap:8px;grid-column:span 2}
.f.s1{grid-column:span 1}.f.s3{grid-column:span 3}.f.s6{grid-column:span 6}
.f label{font:700 12px/1 var(--sans);letter-spacing:.07em;text-transform:uppercase;color:var(--meta)}
.f input,.f textarea{font:400 16px/1.4 var(--sans);color:var(--text);background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:14px 16px;width:100%;
  transition:border-color .2s var(--ease),background-color .2s var(--ease)}
.f textarea{min-height:110px;resize:vertical}
.f input::placeholder,.f textarea::placeholder{color:#5c5c5c}
.f input:focus,.f textarea:focus{outline:none;border-color:var(--lav);background:#232323}
.f input[type=time]{color-scheme:dark}
.submit{display:flex;justify-content:flex-end;padding-top:6px}
.submit .cta-main{margin-top:0;border:0;cursor:pointer}
.err{margin:24px auto 0;max-width:640px;padding:16px 20px;border-radius:16px;background:rgba(251,113,133,.1);color:var(--low);font-weight:600;text-align:center}
.langpick{display:inline-flex;align-items:center;gap:12px;margin-top:18px;font:700 12px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--meta)}
.langpick select,.rk input[type=number],.rk input[type=text]{font:500 16px/1.2 var(--sans);color:var(--text);background:var(--surface-2);border:1px solid var(--border);border-radius:999px;padding:12px 18px;color-scheme:dark}
.langpick select:focus,.rk input:focus{outline:none;border-color:var(--lav)}
.rk td{vertical-align:middle}
.rk input[type=number]{width:96px;border-radius:12px}
.rk input[type=text]{width:100%;min-width:140px;border-radius:12px;font-size:14px;padding:10px 12px}
.rk input[type=checkbox]{width:22px;height:22px;accent-color:#d0b2ff}
@media (max-width:1000px){.samples{grid-template-columns:1fr}.pick{min-height:200px}}
@media (max-width:767px){.f,.f.s1,.f.s3{grid-column:span 6}.form{padding:22px}.seg button{padding:14px 18px;font-size:15px}}
"""

INTRO_JS = """
(() => {
  const tabs = document.querySelectorAll('.seg button');
  const show = (id) => {
    tabs.forEach((t) => t.setAttribute('aria-selected', String(t.dataset.pane === id)));
    document.querySelectorAll('.pane').forEach((p) => { p.hidden = p.id !== id; });
    document.querySelectorAll('#' + id + ' .reveal').forEach((el) => el.classList.add('in'));
  };
  tabs.forEach((t) => t.addEventListener('click', () => show(t.dataset.pane)));
  const lang = document.getElementById('lang');
  if (lang) {
    const sync = () => { document.querySelectorAll('.langv').forEach((i) => { i.value = lang.value; }); localStorage.setItem('p1b:lang', lang.value); };
    const saved = localStorage.getItem('p1b:lang');
    if (saved && [...lang.options].some((o) => o.value === saved)) lang.value = saved;
    lang.addEventListener('change', sync); sync();
  }
  if (location.hash === '#own') show('own');
})();
"""


def render_intro(restaurants, ai, error=None, form=None):
    e = lambda s: html.escape(str(s if s is not None else ""))
    form = form or {}
    v = lambda k: e(form.get(k, [""])[0])
    cards = "".join(
        f'<form method=post action="/build" data-transition data-msg="{e(r["name"])}">'
        f'<input type=hidden name=sample value="{e(key)}"><input type=hidden name=lang value=en class=langv>'
        f'<button class="card hov pick reveal" style="--d:{i * 90}ms" type=submit>'
        f'<span class=label>{e(r["cuisine"])}</span><h3>{e(r["name"])}</h3>'
        f'<span class=row><span>{e(r["city"])}, {e(r["state"])}</span><span class=arrow aria-hidden=true>&rarr;</span></span>'
        f'</button></form>'
        for i, (key, r) in enumerate(restaurants.items()))

    def field(name, label, size="", kind="text", ph="", req=False, tag="input"):
        attrs = f'id="f-{name}" name="{name}" placeholder="{e(ph)}"' + (" required" if req else "")
        ctl = (f'<textarea {attrs}>{v(name)}</textarea>' if tag == "textarea"
               else f'<input {attrs} type="{kind}" value="{v(name)}"' + (' step="0.1" min="0" max="5"' if name.endswith("rating") else "")
               + (' min="0"' if kind == "number" and not name.endswith("rating") else "") + ">")
        return f'<div class="f {size}"><label for="f-{name}">{e(label)}</label>{ctl}</div>'

    own = f"""<form method=post action="/build" class="card form reveal" data-transition data-msg="Building"><input type=hidden name=lang value=en class=langv>
<fieldset class=fs><legend>Restaurant</legend>
{field("name", "Name", "s3", req=True, ph="Sample Chettinad Kitchen")}{field("cuisine", "Cuisine", "s3", req=True, ph="South Indian (Chettinad)")}
{field("address", "Street address", "s3", ph="2100 N Coit Rd")}{field("city", "City", "", req=True, ph="Richardson")}{field("state", "State", "s1", ph="TX")}
{field("zip", "ZIP", "s1", ph="75080")}{field("phone", "Phone", "", "tel", "(972) 555-0142")}{field("website", "Website", "", "url", "https://")}
{field("menu_link", "Menu link", "", "url", "https://")}
</fieldset>
<fieldset class=fs><legend>Menu &amp; area</legend>
{field("menu", "Menu items", "s3", ph="Chicken Biryani 14.99&#10;Masala Dosa 10.99", tag="textarea")}{field("features", "Features", "s3", ph="halal, lunch buffet, open till 11 PM", tag="textarea")}
{field("open", "Opens", "s1", "time")}{field("close", "Closes", "s1", "time")}{field("nearby", "Nearby areas", "", ph="Plano, UTD")}{field("landmark", "Landmark", "", ph="UT Dallas")}
</fieldset>
<fieldset class=fs><legend>Google Business Profile</legend>
{field("categories", "Categories", "s3", ph="Indian restaurant")}{field("description", "Description", "s3", ph="Current profile description")}
{field("photos", "Photos", "s1", "number", "12")}{field("reviews", "Reviews", "s1", "number", "86")}{field("rating", "Rating", "s1", "number", "4.4")}
{field("posts", "Posts, last 30 days", "", "number", "0")}{field("review_keywords", "Words in reviews", "", ph="spicy, friendly")}
</fieldset>
<fieldset class=fs><legend>Top competitor<small>Optional</small></legend>
{field("c_name", "Name", "s3", ph="Biryani Pot Plano")}{field("c_categories", "Categories", "s3", ph="Indian restaurant, Halal restaurant")}
{field("c_photos", "Photos", "s1", "number", "140")}{field("c_reviews", "Reviews", "s1", "number", "612")}{field("c_rating", "Rating", "s1", "number", "4.5")}
{field("c_close", "Closes", "s1", "time")}{field("c_review_keywords", "Words in reviews", "", ph="halal, late night")}
</fieldset>
<div class=submit><button class=cta-main type=submit data-magnetic>Build report <span aria-hidden=true>&rarr;</span></button></div>
</form>"""

    err = f'<div class=err role=alert>{e(error)}</div>' if error else ""
    own_first = bool(form)
    lang_opts = "".join(f'<option value="{k}">{e(native)}{"" if k == "en" else " · " + e(eng)}</option>' for k, (eng, native) in LANGS.items())
    ai_chip = f'<span class=chip>{"AI · " + e(ai.model) if ai.on else "AI · offline"}</span>'
    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><meta name=color-scheme content=dark>
<title>Page One Builder</title>
<link rel=preconnect href="https://fonts.googleapis.com"><link rel=preconnect href="https://fonts.gstatic.com" crossorigin>
<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap">
<style>{REPORT_CSS}{MOTION_CSS}{INTRO_CSS}</style></head><body>
{CURTAIN}<div class=noise aria-hidden=true></div>
<header class=top><a class=logo href="/"><span class=logo-mark>P1</span>pageone</a>{ai_chip}</header>
<main>
<header class="hero intro"><div class=aura aria-hidden=true></div>
  <span class="badge reveal">Maps · Google · AI answers</span>
  <div class=reveal style="--d:80ms"><h1><span class=w style="--i:0">Page</span> <span class=w style="--i:1"><em>One</em></span> <span class=w style="--i:2"><span class=glow data-text="Builder">Builder</span></span></h1></div>
  <div class="seg reveal" style="--d:240ms" role=tablist>
    <button type=button role=tab data-pane=sample aria-selected="{str(not own_first).lower()}">Sample restaurant</button>
    <button type=button role=tab data-pane=own aria-selected="{str(own_first).lower()}">Your restaurant</button>
  </div>
  <label class="langpick reveal" style="--d:300ms">Language <select id=lang>{lang_opts}</select></label>
  {err}
</header>
<section id=sample class=pane{" hidden" if own_first else ""}><div class=samples>{cards}</div></section>
<section id=own class=pane{"" if own_first else " hidden"}>{own}</section>
</main>
<script>{REPORT_JS}{MOTION_JS}{INTRO_JS}</script>
</body></html>"""


def render_rank_form(key, name, keywords, rankings):
    e = lambda s: html.escape(str(s if s is not None else ""))
    rows = []
    for i, k in enumerate(keywords):
        rk = rankings.get(k["keyword"].lower(), {})
        top3 = rk.get("top3", []) + ["", "", ""]
        rows.append(
            f'<tr><td class=kwc>{e(k["keyword"])}<input type=hidden name="kw{i}" value="{e(k["keyword"])}"><input type=hidden name="g{i}" value="{e(k["group"])}"></td>'
            f'<td><input type=number min=1 max=20 name="rank{i}" value="{e(rk.get("maps_rank") or "")}" placeholder="20+" aria-label="Maps rank"></td>'
            f'<td><input type=checkbox name="p1_{i}"{" checked" if rk.get("on_page1") else ""} aria-label="Google page 1"></td>'
            f'<td><input type=checkbox name="ai{i}"{" checked" if rk.get("ai_named") else ""} aria-label="AI names it"></td>'
            + "".join(f'<td><input type=text name="t{j}_{i}" value="{e(top3[j - 1])}" aria-label="Maps #{j}"></td>' for j in (1, 2, 3))
            + "</tr>")
    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><meta name=color-scheme content=dark>
<title>Rankings — {e(name)}</title>
<style>{REPORT_CSS}{MOTION_CSS}{INTRO_CSS}</style></head><body>
<div class=noise aria-hidden=true></div>
<header class=top><a class=logo href="/"><span class=logo-mark>P1</span>pageone</a><a class=pillbtn href="/r/{e(key)}" data-transition>Report</a></header>
<main>
<header class="hero intro"><div class=aura aria-hidden=true></div>
  <span class=badge>Incognito · google.com/maps · google.com · ChatGPT / Gemini / Perplexity</span>
  <h1>{e(name)} <span class=glow data-text="Rankings">Rankings</span></h1>
</header>
<form method=post action="/r/{e(key)}/rankings" class="tablewrap rk">
<table><thead><tr><th>Keyword</th><th>Maps rank</th><th>Page 1</th><th>AI names it</th><th>Maps #1</th><th>Maps #2</th><th>Maps #3</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<div class=submit style="padding:24px"><button class=cta-main type=submit>Save &amp; rebuild <span aria-hidden=true>&rarr;</span></button></div>
</form>
</main>
</body></html>"""


def rankings_from_form(form, path):
    g = lambda k: ((form.get(k) or [""])[0] or "").strip()
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RANK_FIELDS)
        w.writeheader()
        i = 0
        while g(f"kw{i}"):
            w.writerow({"keyword": g(f"kw{i}"), "group": g(f"g{i}"), "maps_rank": g(f"rank{i}"),
                        "on_page1": "yes" if g(f"p1_{i}") else "no", "ai_named": "yes" if g(f"ai{i}") else "no",
                        "top1": g(f"t1_{i}"), "top2": g(f"t2_{i}"), "top3": g(f"t3_{i}")})
            i += 1


def restaurant_from_form(f):
    g = lambda k, d="": ((f.get(k) or [""])[0] or "").strip() or d
    items = lambda s: [x.strip() for x in re.split(r"[,;\n]", s) if x.strip()]
    num = lambda k, cast=int: cast(float(g(k, "0")))
    name, city = g("name"), g("city")
    if not name or not city:
        raise ValueError("Name and city are required.")
    cuisine = g("cuisine", "Restaurant")
    menu = []
    for line in items(g("menu")):
        m = re.match(r"(.+?)\s*\$?(\d+(?:\.\d{1,2})?)$", line)
        item, price = (m.group(1), float(m.group(2))) if m else (line, None)
        menu.append({"item": item.title() if item.islower() else item, "price": price, "desc": ""})
    if not menu:
        menu = [{"item": f"{cuisine.split('(')[0].strip()} Special", "price": None, "desc": ""}]
    nearby = items(g("nearby")) or [city]
    competitors = []
    if g("c_name"):
        competitors.append({
            "name": g("c_name"), "categories": items(g("c_categories")), "description": "",
            "photos": num("c_photos"), "reviews": num("c_reviews"), "rating": num("c_rating", float),
            "posts_last_30d": 0, "review_keywords": items(g("c_review_keywords")),
            "menu": "", "hours": {"open": "11:00", "close": g("c_close", "22:00")},
        })
    return {
        "name": name, "cuisine": cuisine, "cuisine_short": cuisine.split("(")[0].strip(),
        "signature": menu[0]["item"].split()[-1].lower(),
        "address": g("address"), "city": city, "state": g("state", "TX").upper(), "zip": g("zip"),
        "lat": 32.9857, "lng": -96.7502, "phone": g("phone"), "website": g("website"), "menu_link": g("menu_link"),
        "nearby": nearby, "landmark": g("landmark", nearby[-1]),
        "features": items(g("features")) or ["dine-in and takeout"],
        "hours": {"open": g("open", "11:00"), "close": g("close", "22:00"), "days": "Mo-Su"},
        "menu": menu,
        "profile": {"categories": items(g("categories")) or [f"{cuisine.split('(')[0].strip()} restaurant"],
                    "description": g("description"), "photos": num("photos"), "reviews": num("reviews"),
                    "rating": num("rating", float), "posts_last_30d": num("posts"),
                    "review_keywords": items(g("review_keywords"))},
        "competitors": competitors,
    }


def cmd_serve(args):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, urlparse
    import traceback

    restaurants, ai = get_restaurants(args), AI(args.offline)
    nav_back = ('<span style="display:flex;gap:10px;flex-wrap:wrap">'
                '<a class=pillbtn href="/" data-transition data-magnetic>New report</a>'
                '<form method=post action="/build" style="margin:0" data-transition data-msg="Rebuilding">'
                '<input type=hidden name=sample value="__KEY__"><input type=hidden name=lang value="__LANG__">'
                '<input type=hidden name=rebuild value=1><button class=pillbtn type=submit data-magnetic>Rebuild</button></form>'
                '<button class=pillbtn type=button onclick="print()" data-magnetic>Export PDF</button></span>')
    downloads = {"report.md": "text/markdown", "content.json": "application/json", "schema.html": "text/plain"}

    class Handler(BaseHTTPRequestHandler):
        def send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
            data = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, val in (extra or {}).items():
                self.send_header(k, val)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                return self.send(200, render_intro(restaurants, ai))
            m = re.fullmatch(r"/r/([a-z0-9-]+)/rankings", path)
            if m and (OUT_DIR / m.group(1) / "keywords.json").exists():
                folder = OUT_DIR / m.group(1)
                kws = json.loads((folder / "keywords.json").read_text())["keywords"]
                saved = json.loads((folder / "restaurant.json").read_text()) if (folder / "restaurant.json").exists() else {}
                ranks = read_rankings(folder / "rankings.csv") if (folder / "rankings.csv").exists() else {}
                name = saved.get("restaurant", {}).get("name", m.group(1))
                return self.send(200, render_rank_form(m.group(1), name, kws, ranks))
            m = re.fullmatch(r"/r/([a-z0-9-]+)/?(report\.md|content\.json|schema\.html)?", path)
            if m:
                folder = OUT_DIR / m.group(1)
                if m.group(2):
                    f = folder / m.group(2)
                    if f.exists():
                        return self.send(200, f.read_bytes(), downloads[m.group(2)] + "; charset=utf-8")
                elif (folder / "report.html").exists():
                    page = (folder / "report.html").read_text()
                    saved = {}
                    if (folder / "restaurant.json").exists():
                        saved = json.loads((folder / "restaurant.json").read_text())
                    lang = saved.get("lang", "en")
                    sample = m.group(1) if m.group(1) in restaurants else ""
                    back = (nav_back.replace("__KEY__", sample or m.group(1)).replace("__LANG__", lang)
                            if sample else
                            nav_back.replace('<form method=post action="/build" style="margin:0" data-transition data-msg="Rebuilding">'
                                             '<input type=hidden name=sample value="__KEY__"><input type=hidden name=lang value="__LANG__">'
                                             '<input type=hidden name=rebuild value=1><button class=pillbtn type=submit data-magnetic>Rebuild</button></form>', ''))
                    back = back.replace('<a class=pillbtn href="/" data-transition data-magnetic>New report</a>',
                                        f'<a class=pillbtn href="/r/{m.group(1)}/rankings" data-transition data-magnetic>Enter rankings</a>'
                                        f'<a class=pillbtn href="/" data-transition data-magnetic>New report</a>', 1)
                    page = page.replace('<button class=pillbtn type=button onclick="print()" data-magnetic>Export PDF</button>', back, 1)
                    return self.send(200, page)
            self.send(404, render_intro(restaurants, ai, "Not found."))

        def do_POST(self):
            path = urlparse(self.path).path
            form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode(), keep_blank_values=True)
            m = re.fullmatch(r"/r/([a-z0-9-]+)/rankings", path)
            if m and (OUT_DIR / m.group(1) / "restaurant.json").exists():
                key = m.group(1)
                saved = json.loads((OUT_DIR / key / "restaurant.json").read_text())
                rankings_from_form(form, OUT_DIR / key / "rankings.csv")
                build_report(saved["restaurant"], key, ai, rankings_path=OUT_DIR / key / "rankings.csv",
                             log=lambda msg: print(f"[{key}] {msg}"), lang=saved.get("lang", "en"))
                return self.send(303, "", extra={"Location": f"/r/{key}"})
            if path != "/build":
                return self.send(404, "Not found", "text/plain")
            try:
                key = (form.get("sample") or [""])[0]
                lang = (form.get("lang") or ["en"])[0]
                lang = lang if lang in LANGS else "en"
                rebuild = (form.get("rebuild") or [""])[0] in {"1", "true", "yes"}
                if key:
                    if key not in restaurants:
                        raise ValueError("Unknown sample.")
                    r, refresh = json.loads(json.dumps(restaurants[key])), rebuild
                    report = OUT_DIR / key / "report.html"
                    saved_lang = ""
                    if (OUT_DIR / key / "restaurant.json").exists():
                        saved_lang = json.loads((OUT_DIR / key / "restaurant.json").read_text()).get("lang", "")
                    if report.exists() and not rebuild and saved_lang == lang:
                        return self.send(303, "", extra={"Location": f"/r/{key}"})
                else:
                    r, refresh = restaurant_from_form(form), True
                    key = slug(r["name"])[:60] or "restaurant"
                build_report(r, key, ai, refresh=refresh, log=lambda msg: print(f"[{key}] {msg}"), lang=lang)
                self.send(303, "", extra={"Location": f"/r/{key}"})
            except ValueError as err:
                self.send(400, render_intro(restaurants, ai, str(err), form))
            except Exception as err:
                traceback.print_exc()
                self.send(500, render_intro(restaurants, ai, f"Build failed: {err}", form))

        def log_message(self, fmt, *a):
            pass

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{args.port}/"
    print(f"Page One Builder running at {url}" + ("" if ai.on else "  (AI offline)"))
    if not args.no_open:
        import webbrowser
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


def main():
    load_dotenv()
    p = argparse.ArgumentParser(description="Page One Builder: win 10 local keywords on Maps, Google and AI answers.")
    p.add_argument("--offline", action="store_true", help="skip Gemini and use templates")
    p.add_argument("--csv", help="restaurants.csv from the event")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="list restaurants").set_defaults(fn=cmd_list)

    k = sub.add_parser("keywords", help="generate 10 keywords and a rankings sheet to fill in")
    k.add_argument("-r", "--restaurant", default="chettinad")
    k.set_defaults(fn=cmd_keywords)

    for name, help_ in (("build", "full report: gaps, content, schema, 30-day plan"), ("demo", "build with sample rankings")):
        b = sub.add_parser(name, help=help_)
        b.add_argument("-r", "--restaurant", default="chettinad")
        b.add_argument("--rankings", help="filled-in rankings.csv")
        b.add_argument("--grid", help="filled-in grid.csv (rank at center, 1, 3, 5 miles)")
        b.add_argument("--competitors", help="competitors.csv with real top-3 profiles")
        b.add_argument("--sample-ranks", action="store_true", default=(name == "demo"))
        b.add_argument("--refresh", action="store_true", help="regenerate keywords")
        b.add_argument("--lang", choices=list(LANGS), default="en", help="language for generated content")
        b.add_argument("--open", action="store_true", default=(name == "demo"), help="open the report in a browser")
        b.set_defaults(fn=cmd_build)

    sv = sub.add_parser("serve", help="web app: intro page, build reports in the browser")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--no-open", action="store_true")
    sv.set_defaults(fn=cmd_serve)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
