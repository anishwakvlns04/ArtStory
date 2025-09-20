const uploadForm = document.getElementById('uploadForm');
const storyOutput = document.getElementById('storyOutput');
const genCaptionsBtn = document.getElementById('genCaptionsBtn');
const captionsList = document.getElementById('captionsList');
const storefrontPreview = document.getElementById('storefrontPreview');

let currentProductId = null;

// Handle upload form submit + story generation
uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    try {
        const formData = new FormData(uploadForm);

        // 1. Upload product
        const res = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        currentProductId = data.product_id;

        // 2. Generate story
        const storyRes = await fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: currentProductId, mode: 'story' })
        });

        const storyData = await storyRes.json();

        // Show results in UI
        storyOutput.innerHTML = `
            <h3>${storyData.short_description}</h3>
            <p>${storyData.story}</p>
        `;

        updatePreview(storyData.short_description);
    } catch (err) {
        console.error("Error generating story:", err);
        storyOutput.innerHTML = `<p style="color:red;">❌ Failed to generate story. Try again.</p>`;
    }
});

// Handle social captions generation
genCaptionsBtn.addEventListener('click', async () => {
    if (!currentProductId) {
        alert('Please upload and generate story first.');
        return;
    }

    try {
        const res = await fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: currentProductId, mode: 'captions' })
        });

        const data = await res.json();

        captionsList.innerHTML = '';
        data.captions.forEach(caption => {
            const li = document.createElement('li');
            li.textContent = caption;
            captionsList.appendChild(li);
        });
    } catch (err) {
        console.error("Error generating captions:", err);
        captionsList.innerHTML = `<li style="color:red;">❌ Failed to load captions</li>`;
    }
});

// Update storefront preview
function updatePreview(shortDesc) {
    if (!currentProductId) return;
    storefrontPreview.innerHTML = `
        <h3>🛍️ Product ID: ${currentProductId}</h3>
        <p>${shortDesc}</p>
    `;
}
