from flask import Flask, request, jsonify, send_from_directory, render_template
from werkzeug.utils import secure_filename
import os
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS, OPENAI_API_KEY
from database import save_product, get_product, update_product
from ai import generate_story_and_description, generate_captions

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    """Check if the file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ----------------- ROUTES -----------------

@app.route('/')
def index():
    """Serve the frontend UI."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    """Handle product upload (image + metadata)."""
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400

    image = request.files['image']
    if not image or image.filename == '' or not allowed_file(image.filename):
        return jsonify({'error': 'Invalid image format'}), 400

    # Save image
    fname = secure_filename(image.filename)
    img_path = os.path.join(app.config['UPLOAD_FOLDER'], fname)
    image.save(img_path)

    # Form data
    title = request.form.get('product', '')
    description = request.form.get('description', '')
    category = request.form.get('category', '')
    price = request.form.get('price', '')
    materials = request.form.get('materials', '')
    origin = request.form.get('origin', '')
    artisan_bio = request.form.get('artisan_bio', '')

    # Save to DB
    product_id = save_product(
        title=title,
        category=category,
        price=price,
        materials=materials,
        origin=origin,
        artisan_bio=artisan_bio,
        image_path=os.path.join('uploads', fname),  # relative for frontend access
        description=description
    )

    return jsonify({'product_id': product_id, 'message': 'Product uploaded successfully'})


@app.route('/generate', methods=['POST'])
def generate():
    """Generate AI-based content: story, captions, or preview."""
    data = request.get_json(force=True)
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
            'title': product.get('title', ''),
            'image': '/' + product['image_path'].replace("\\", "/"),
            'short_description': product.get('short_description', '')
        }
        return jsonify(snippet)

    return jsonify({'error': 'Invalid mode. Use story, captions, or preview'}), 400


@app.route('/product/<int:pid>', methods=['GET'])
def get_product_info(pid):
    """Fetch full product details by ID."""
    product = get_product(pid)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    return jsonify(product)


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    """Serve uploaded images."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ----------------- ENTRY -----------------
if __name__ == '__main__':
    app.run(debug=True)
