"""Marks & Spencer demo storefront with an embedded CX Agent Studio assistant.

A small multi-page Flask app intended to run on Cloud Run. The chat widget
lives in templates/base.html and therefore appears on every page; its
deployment name is configurable via the CES_DEPLOYMENT_NAME environment
variable so the same image can point at a different agent without a rebuild.
"""

import datetime
import os

from flask import Flask, abort, render_template

app = Flask(__name__)

# CX Agent Studio (Conversational Agents / CES) deployment that backs the chat
# widget. Overridable at deploy time with --set-env-vars CES_DEPLOYMENT_NAME=...
app.config["CES_DEPLOYMENT_NAME"] = os.environ.get(
    "CES_DEPLOYMENT_NAME",
    "projects/443180956629/locations/us/apps/"
    "3e0fe8dc-ee96-4c8f-884c-4d4337548299/deployments/"
    "978b2391-0405-4e03-a781-54c61c730754",
)

# Storefront navigation. Keys double as the ?category= filter on /shop.
CATEGORIES = [
    {"key": "womenswear", "label": "Womenswear"},
    {"key": "menswear", "label": "Menswear"},
    {"key": "food", "label": "Food & Wine"},
    {"key": "home", "label": "Home & Living"},
]

# Demo catalogue. Imagery is served from Unsplash (independent of the widget's
# own url-allowlist, which only governs images rendered inside the chat).
PRODUCTS = [
    {
        "id": "w-coat",
        "name": "Wool-Blend Belted Coat",
        "category": "womenswear",
        "price": 89.00,
        "image": "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?auto=format&fit=crop&w=640&q=80",
        "blurb": "Tailored longline coat in a warm wool blend with a self-tie belt.",
    },
    {
        "id": "w-knit",
        "name": "Pure Cashmere Crew Jumper",
        "category": "womenswear",
        "price": 65.00,
        "image": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?auto=format&fit=crop&w=640&q=80",
        "blurb": "Supremely soft cashmere in a relaxed everyday fit.",
    },
    {
        "id": "w-dress",
        "name": "Midi Tea Dress",
        "category": "womenswear",
        "price": 39.50,
        "image": "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?auto=format&fit=crop&w=640&q=80",
        "blurb": "Floral print midi with a flattering waist tie.",
    },
    {
        "id": "m-shirt",
        "name": "Pure Cotton Oxford Shirt",
        "category": "menswear",
        "price": 29.50,
        "image": "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?auto=format&fit=crop&w=640&q=80",
        "blurb": "A wardrobe staple in breathable pure cotton, easy to iron.",
    },
    {
        "id": "m-chino",
        "name": "Slim Fit Stretch Chinos",
        "category": "menswear",
        "price": 35.00,
        "image": "https://images.unsplash.com/photo-1473966968600-fa801b869a1a?auto=format&fit=crop&w=640&q=80",
        "blurb": "Comfortable stretch cotton chinos for work or weekend.",
    },
    {
        "id": "m-knit",
        "name": "Merino Wool Zip Jumper",
        "category": "menswear",
        "price": 45.00,
        "image": "https://images.unsplash.com/photo-1614975059251-992f11792b9f?auto=format&fit=crop&w=640&q=80",
        "blurb": "Fine-gauge merino with a smart funnel neck.",
    },
    {
        "id": "f-hamper",
        "name": "Collection Wine & Treats Hamper",
        "category": "food",
        "price": 50.00,
        "image": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?auto=format&fit=crop&w=640&q=80",
        "blurb": "A curated hamper of biscuits, chocolates and a bottle of red.",
    },
    {
        "id": "f-tea",
        "name": "Gold Tea Selection, 80 Bags",
        "category": "food",
        "price": 4.50,
        "image": "https://images.unsplash.com/photo-1597318181409-cf64d0b5d8a2?auto=format&fit=crop&w=640&q=80",
        "blurb": "The nation's favourite brew, expertly blended.",
    },
    {
        "id": "f-choc",
        "name": "Swiss Milk Chocolate Selection",
        "category": "food",
        "price": 8.00,
        "image": "https://images.unsplash.com/photo-1548907040-4baa42d10919?auto=format&fit=crop&w=640&q=80",
        "blurb": "Smooth Swiss chocolates in a giftable box.",
    },
    {
        "id": "h-bedding",
        "name": "Pure Cotton Sateen Bedding Set",
        "category": "home",
        "price": 49.00,
        "image": "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?auto=format&fit=crop&w=640&q=80",
        "blurb": "Crisp 300-thread-count sateen for a hotel-quality night's sleep.",
    },
    {
        "id": "h-candle",
        "name": "Apothecary Scented Candle",
        "category": "home",
        "price": 12.50,
        "image": "https://images.unsplash.com/photo-1602874801006-e26c4c5b5e6a?auto=format&fit=crop&w=640&q=80",
        "blurb": "Hand-poured candle with notes of amber and cedarwood.",
    },
    {
        "id": "h-towel",
        "name": "Egyptian Cotton Towel",
        "category": "home",
        "price": 10.00,
        "image": "https://images.unsplash.com/photo-1620912189865-1e8a1d1a0a3f?auto=format&fit=crop&w=640&q=80",
        "blurb": "Plush, absorbent and beautifully soft.",
    },
]

CATEGORY_LABELS = {c["key"]: c["label"] for c in CATEGORIES}


@app.context_processor
def inject_globals():
    """Values available to every template (nav + chat config + footer year)."""
    return {
        "categories": CATEGORIES,
        "ces_deployment_name": app.config["CES_DEPLOYMENT_NAME"],
        "current_year": datetime.date.today().year,
    }


@app.route("/")
def home():
    featured = [p for p in PRODUCTS if p["id"] in {"w-coat", "m-shirt", "f-hamper", "h-bedding"}]
    return render_template("index.html", featured=featured)


@app.route("/shop")
def shop():
    from flask import request

    selected = request.args.get("category", "all")
    if selected != "all" and selected not in CATEGORY_LABELS:
        selected = "all"
    if selected == "all":
        products = PRODUCTS
        heading = "Shop all"
    else:
        products = [p for p in PRODUCTS if p["category"] == selected]
        heading = CATEGORY_LABELS[selected]
    return render_template(
        "shop.html", products=products, selected=selected, heading=heading
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    # Local development server. In the container, gunicorn serves main:app.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), debug=True)
