from flask import Flask, request, jsonify, send_from_directory, render_template
from werkzeug.utils import secure_filename
import os
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS, OPENAI_API_KEY
from database import save_product, get_product, update_product
from ai import generate_story_and_description, generate_captions

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Serve frontend
@app.route('/')
def index():
    return render_template('index.html')

# Upload product
@app.route('/upload', methods=['POST'])
def upload():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    image = request.files['image']
    if image.filename == '' or not allowed_file(image.filename):
        return jsonify({'error': 'Invalid image'}), 400

    fname = secure_filename(image.filename)
    path = os.path.join(app.config['UPLOAD_FOLDER'], fname)
    image.save(path)

    # Collect form fields
    title = request.form.get('title', '')
    category = request.form.get('category', '')
    price = request.form.get('price', '')
    materials = request.form.get('materials', '')
    origin = request.form.get('origin', '')
    artisan_bio = request.form.get('artisan_bio', '')

    product_id = save_product(title, category, price, materials, origin, artisan_bio, path)
    return jsonify({'product_id': product_id})

# Generate story, captions, or preview
@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    pid = data.get('product_id')
    mode = data.get('mode')

    product = get_product(pid)
    if not product:
        return jsonify({'error': 'Product not found'}), 404

    if mode == 'story':
        story, short_desc = generate_story_and_description(product)
        update_product(pid, story=story, short_description=short_desc)
        return jsonify({'story': story, 'short_description': short_desc})

    elif mode == 'captions':
        captions = generate_captions(product)
        update_product(pid, captions=captions)
        return jsonify({'captions': captions})

    elif mode == 'preview':
        snippet = {
            'title': product['title'],
            'image': '/' + product['image_path'].replace("\\","/"),
            'short_description': product['short_description']
        }
        return jsonify(snippet)

    else:
        return jsonify({'error': 'Unknown mode'}), 400

# Get product info
@app.route('/product/<int:pid>', methods=['GET'])
def get_product_info(pid):
    product = get_product(pid)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    return jsonify(product)

# Serve uploaded images
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)
