const uploadForm = document.getElementById('uploadForm');
const storyOutput = document.getElementById('storyOutput');
const genCaptionsBtn = document.getElementById('genCaptionsBtn');
const captionsList = document.getElementById('captionsList');
const storefrontPreview = document.getElementById('storefrontPreview');

let currentProductId = null;
let useMock = true; // set to true for frontend testing without OpenAI

// ----------------------------
// Update storefront preview
// ----------------------------
function updatePreview(shortDesc) {
    if (!currentProductId) return;
    storefrontPreview.innerHTML = `
        <h3>🛍️ Product ID: ${currentProductId}</h3>
        <p>${shortDesc}</p>
    `;
}

// ----------------------------
// Handle upload + story + captions
// ----------------------------
uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const submitBtn = uploadForm.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    storyOutput.innerHTML = `<p>Generating story...</p>`;
    captionsList.innerHTML = '';
    
    try {
        // 1️⃣ Upload form data including image
        const formData = new FormData(uploadForm);
        let uploadData;

        if (useMock) {
            currentProductId = Date.now();
            uploadData = { product_id: currentProductId };
        } else {
            const uploadRes = await fetch('/upload', { method: 'POST', body: formData });
            uploadData = await uploadRes.json();
            if (!uploadRes.ok) throw new Error(uploadData.error || 'Upload failed');
            currentProductId = uploadData.product_id;
        }

        // 2️⃣ Generate story
        let storyData;
        if (useMock) {
            storyData = {
                story: `Story about ${formData.get('product') || 'your product'}...`,
                short_description: `${formData.get('product') || 'Product'} – handcrafted artisan product.`
            };
        } else {
            const storyRes = await fetch('/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ product_id: currentProductId, mode: 'story' })
            });
            storyData = await storyRes.json();
            if (!storyRes.ok) throw new Error(storyData.error || 'Story generation failed');
        }

        // Show story in UI
        storyOutput.innerHTML = `
            <h3>${storyData.short_description}</h3>
            <p>${storyData.story}</p>
        `;
        updatePreview(storyData.short_description);

        // 3️⃣ Generate captions
        let captions;
        if (useMock) {
            captions = [
                `Check out ${formData.get('product') || 'this product'}! #handmade #artisan`,
                `Discover ${formData.get('product') || 'this product'} today! #supportlocal #unique`,
                `Elevate your space with ${formData.get('product') || 'this product'}! #craftsmanship #love`
            ];
        } else {
            const res = await fetch('/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ product_id: currentProductId, mode: 'captions' })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Caption generation failed');
            captions = data.captions;
        }

        // Show captions in UI
        captionsList.innerHTML = '';
        captions.forEach(caption => {
            const li = document.createElement('li');
            li.textContent = caption;
            captionsList.appendChild(li);
        });

    } catch (err) {
        console.error("Error:", err);
        storyOutput.innerHTML = `<p style="color:red;">❌ ${err.message}</p>`;
        captionsList.innerHTML = `<li style="color:red;">❌ Failed to generate captions</li>`;
    } finally {
        submitBtn.disabled = false;
    }
});
