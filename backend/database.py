import os
import json
from datetime import datetime

# Path for JSON DB
DB_FILE = os.path.join(os.path.dirname(__file__), 'products.json')

# Ensure the JSON file exists
if not os.path.exists(DB_FILE):
    with open(DB_FILE, 'w') as f:
        json.dump([], f)


def load_products():
    """Load all products from JSON file."""
    with open(DB_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_products(products):
    """Save all products back to JSON file."""
    with open(DB_FILE, 'w') as f:
        json.dump(products, f, indent=2)


def save_product(**kwargs):
    """Add a new product and return its ID."""
    products = load_products()
    product_id = len(products) + 1

    product = {
        "id": product_id,
        "created_at": datetime.now().isoformat(),
        "title": kwargs.get("title", ""),
        "description": kwargs.get("description", ""),
        "category": kwargs.get("category", ""),
        "price": kwargs.get("price", ""),
        "materials": kwargs.get("materials", ""),
        "origin": kwargs.get("origin", ""),
        "artisan_bio": kwargs.get("artisan_bio", ""),
        "image_path": kwargs.get("image_path", ""),
        "story": "",
        "short_description": "",
        "captions": []
    }

    products.append(product)
    save_products(products)
    return product_id


def get_product(product_id):
    """Fetch a product by ID."""
    products = load_products()
    for p in products:
        if p["id"] == product_id:
            return p
    return None


def update_product(product_id, **kwargs):
    """Update product fields by ID."""
    products = load_products()
    for p in products:
        if p["id"] == product_id:
            p.update(kwargs)
            break
    save_products(products)
