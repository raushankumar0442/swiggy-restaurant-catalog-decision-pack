import csv
import os
import random

rng = random.Random(3030)
os.makedirs("data", exist_ok=True)

TIER1 = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
TIER2 = ["Jaipur", "Lucknow", "Indore", "Kochi"]
CITY_SIZE = {"Mumbai": 1.5, "Delhi": 1.5, "Bengaluru": 1.4, "Hyderabad": 1.1, "Chennai": 1.0,
             "Kolkata": 0.9, "Pune": 0.9, "Ahmedabad": 0.7, "Jaipur": 0.5, "Lucknow": 0.5,
             "Indore": 0.4, "Kochi": 0.4}

# cuisine: (monthly orders per restaurant at the baseline, share of listings, mean price for two, mean rating)
CUISINES = {
    "North Indian": (520, 0.16, 520, 4.0),
    "Biryani":      (610, 0.09, 430, 4.1),
    "South Indian": (430, 0.10, 260, 4.2),
    "Chinese":      (400, 0.11, 380, 3.9),
    "Fast Food":    (480, 0.12, 300, 3.8),
    "Pizza":        (350, 0.07, 560, 4.0),
    "Desserts":     (220, 0.07, 330, 4.5),
    "Healthy Bowls": (150, 0.04, 720, 4.3),
    "Street Food":  (300, 0.06, 190, 4.0),
    "Continental":  (160, 0.05, 1050, 4.1),
    "Mughlai":      (330, 0.06, 640, 4.2),
    "Bakery":       (240, 0.07, 240, 4.4),
}
names_a = ["Spice", "Royal", "Tasty", "Urban", "Golden", "Little", "Grand", "Fresh", "Desi", "Classic",
           "Happy", "Silver", "Flavour", "Hungry", "Cafe", "Magic"]
names_b = ["Kitchen", "Bites", "Corner", "House", "Junction", "Palace", "Hub", "Table", "Plate", "Darbar"]

def price_tier_effect(cuisine, price):
    # each cuisine has a price sweet spot; demand falls away from it
    sweet = CUISINES[cuisine][2]
    gap = abs(price - sweet) / sweet
    return max(0.35, 1.0 - 0.55 * gap)

rows = []
rid = 1
for _ in range(1500):
    city = rng.choices(list(CITY_SIZE), weights=[CITY_SIZE[c] for c in CITY_SIZE], k=1)[0]
    cuisine = rng.choices(list(CUISINES), weights=[v[1] for v in CUISINES.values()], k=1)[0]
    base, share, mean_price, mean_rating = CUISINES[cuisine]
    price = int(round(max(80, rng.gauss(mean_price, mean_price * 0.35)) / 10.0) * 10)
    rating = round(min(5.0, max(2.5, rng.gauss(mean_rating, 0.35))), 1)
    rating_count = int(max(5, rng.gauss(900, 500)))
    chain = "Yes" if rng.random() < 0.22 else "No"
    mult = CITY_SIZE[city] * price_tier_effect(cuisine, price) * (0.7 + 0.12 * rating)
    orders = int(max(5, base * mult * rng.lognormvariate(0, 0.30) / 1.3))
    name = f"{rng.choice(names_a)} {rng.choice(names_b)} {rid}"
    rows.append([rid, name, city, cuisine, price, rating, rating_count, orders, chain])
    rid += 1

# Tier-2 cities are included in the extract but are out of scope for the analysis
for _ in range(120):
    city = rng.choice(TIER2)
    cuisine = rng.choices(list(CUISINES), weights=[v[1] for v in CUISINES.values()], k=1)[0]
    base, share, mean_price, mean_rating = CUISINES[cuisine]
    price = int(round(max(80, rng.gauss(mean_price, mean_price * 0.35)) / 10.0) * 10)
    rating = round(min(5.0, max(2.5, rng.gauss(mean_rating, 0.35))), 1)
    mult = CITY_SIZE[city] * price_tier_effect(cuisine, price) * (0.7 + 0.12 * rating)
    orders = int(max(5, base * mult * rng.lognormvariate(0, 0.30) / 1.3))
    name = f"{rng.choice(names_a)} {rng.choice(names_b)} {rid}"
    rows.append([rid, name, city, cuisine, price, rating, int(max(5, rng.gauss(500, 300))), orders,
                 "Yes" if rng.random() < 0.2 else "No"])
    rid += 1

# ---- plant the defects (after the clean values exist) ----
city_variants = {"Bengaluru": ["Bangalore", "bengaluru", "Bengaluru "], "Delhi": ["New Delhi", "delhi", "DELHI"],
                 "Mumbai": ["Bombay", "mumbai "], "Kolkata": ["Calcutta", "kolkata"], "Chennai": ["chennai", "Madras"]}
cuisine_variants = {"North Indian": ["north indian", "North-Indian", "North Indian "],
                    "Fast Food": ["fast food", "Fastfood"], "South Indian": ["south indian", "South-Indian"],
                    "Healthy Bowls": ["healthy bowls", "Healthy-Bowls"]}
for r in rows:
    if r[2] in city_variants and rng.random() < 0.10:
        r[2] = rng.choice(city_variants[r[2]])
    if r[3] in cuisine_variants and rng.random() < 0.12:
        r[3] = rng.choice(cuisine_variants[r[3]])
    if rng.random() < 0.06:
        r[5] = ""                       # blank rating
    if r[4] >= 400 and rng.random() < 0.025:
        r[4] = r[4] * 10                # price typed with an extra zero
    if rng.random() < 0.006:
        r[5] = 45                       # rating typed without the decimal point
    if rng.random() < 0.008:
        r[7] = -r[7]                    # negative order count
    if rng.random() < 0.05:
        r[8] = rng.choice(["yes", "Y"]) if r[8] == "Yes" else rng.choice(["no", "N"])

dups = rng.sample(range(len(rows)), 45)
for i in dups:
    rows.append(list(rows[i]))
rng.shuffle(rows)

with open("data/restaurants_raw.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["restaurant_id", "restaurant_name", "city", "cuisine", "price_for_two", "rating",
                "rating_count", "monthly_orders", "is_chain"])
    w.writerows(rows)
print("data/restaurants_raw.csv written:", len(rows), "rows")
