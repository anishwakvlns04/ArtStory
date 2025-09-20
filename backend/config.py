import os

# Folder to save uploaded images
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Allowed image extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# OpenAI API key (replace with your actual key)
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE"
