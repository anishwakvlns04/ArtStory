import os
import json
import openai
from dotenv import load_dotenv

load_dotenv()  # loads .env file
openai.api_key = os.getenv("OPENAI_API_KEY")

# ----------------------------
# Helper: Safe JSON parsing
# ----------------------------
def safe_json_parse(content, fallback):
    try:
        return json.loads(content)
    except Exception:
        return fallback

# ----------------------------
# Main: Generate story + short description
# ----------------------------
def generate_story_and_description(product, use_mock=False):
    if use_mock:
        # Mock response for frontend testing
        story = f"Story about {product.get('title','Unknown')} crafted with love."
        short_desc = f"{product.get('title','Unknown')} – handcrafted artisan product."
        return story, short_desc

    prompt = f"""
    You are a storyteller marketing assistant for a local artisan.

    Task: Return valid JSON ONLY with two fields:
    - story: a heartwarming product story
    - short_description: a concise 2–3 sentence product description

    Product info:
    Title: {product.get('title','')}
    Materials: {product.get('materials','')}
    Origin: {product.get('origin','')}
    Artisan Bio: {product.get('artisan_bio','')}
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",  # compatible with openai==0.28.0
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=300
    )

    content = response["choices"][0]["message"]["content"].strip()

    parsed = safe_json_parse(content, {
        "story": content,
        "short_description": content[:150]
    })

    return parsed["story"], parsed["short_description"]

# ----------------------------
# Generate social captions
# ----------------------------
def generate_captions(product, use_mock=False):
    if use_mock:
        # Mock captions for frontend testing
        return [
            f"Check out {product.get('title','Unknown')}! #handmade #artisan",
            f"Discover {product.get('title','Unknown')} today! #supportlocal #unique",
            f"Elevate your space with {product.get('title','Unknown')}! #craftsmanship #love"
        ]

    prompt = f"""
    Create 3 engaging social media captions for the product "{product.get('title','')}".
    Each caption should have a call-to-action and hashtags.

    Return valid JSON ONLY as an array of strings:
    ["caption1", "caption2", "caption3"]
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
        max_tokens=200
    )

    content = response["choices"][0]["message"]["content"].strip()

    parsed = safe_json_parse(content, [content])
    return parsed
