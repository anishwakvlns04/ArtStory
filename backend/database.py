import os
import json
from datetime import datetime

# Ensure the JSON file exists
DB_FILE = os.path.join(os.path.dirname(__file__), 'products.json')

if not os.path.exists(DB_FILE):
    with open(DB_FILE, 'w') as f:
        json.dump([], f)

def load_products():
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_products(products):
    with open(DB_FILE, 'w') as f:
        json.dump(products, f, indent=2)

def save_product(**kwargs):
    products = load_products()
    product_id = len(products) + 1
    kwargs['id'] = product_id
    kwargs['created_at'] = datetime.now().isoformat()
    products.append(kwargs)
    save_products(products)
    return product_id

def get_product(product_id):
    products = load_products()
    for p in products:
        if p['id'] == product_id:
            return p
    return None

def update_product(product_id, **kwargs):
    products = load_products()
    for p in products:
        if p['id'] == product_id:
            p.update(kwargs)
            break
    save_products(products)
