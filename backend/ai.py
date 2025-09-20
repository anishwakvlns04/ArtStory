import os
import openai
from dotenv import load_dotenv

load_dotenv()  # loads .env file
openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_story_and_description(product):
    prompt = f"""
    You are a storyteller marketing assistant for a local artisan.
    Write a heartwarming story for the product titled "{product['title']}".
    Include materials: {product.get('materials','')}, origin: {product.get('origin','')}, 
    and artisan bio: {product.get('artisan_bio','')}.
    Then write a short 2-3 sentence description suitable for product pages.
    Return as JSON with fields: story, short_description
    """
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0.7,
        max_tokens=300
    )
    content = response["choices"][0]["message"]["content"]
    import json
    try:
        return json.loads(content)["story"], json.loads(content)["short_description"]
    except:
        # fallback if JSON parsing fails
        return content, content[:150]

def generate_captions(product):
    prompt = f"""
    Create 3 engaging social media captions for the product "{product['title']}".
    Include a call-to-action and relevant hashtags.
    Return as a JSON array: ["caption1", "caption2", "caption3"]
    """
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0.8,
        max_tokens=200
    )
    content = response["choices"][0]["message"]["content"]
    import json
    try:
        return json.loads(content)
    except:
        # fallback if JSON parsing fails
        return [content]
