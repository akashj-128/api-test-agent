const fileInput = document.getElementById("file");
const filenameDiv = document.getElementById("filename");
let messageTimeout;
let selectedRating = 0;

function showStatusMessage(text, type) {
  const msg = document.getElementById("message");
  if (!msg) return;

  clearTimeout(messageTimeout);
  msg.className = "message " + type;
  msg.innerText = text;
  msg.style.display = "block";
  msg.style.opacity = "1";

  messageTimeout = setTimeout(() => {
    msg.style.opacity = "0";
    setTimeout(() => { msg.style.display = "none"; }, 300);
  }, 4000);
}

if (fileInput) {
  fileInput.addEventListener("change", function() {
    if (this.files && this.files.length) {
      filenameDiv.innerText = this.files[0].name;
      filenameDiv.style.display = "inline-block";
    } else {
      filenameDiv.innerText = "";
      filenameDiv.style.display = "none";
    }
  });
}

async function uploadFile() {
  const fileEl = document.getElementById("file");
  if (!fileEl || !fileEl.files) return;

  const file = fileEl.files[0];
  const msg = document.getElementById("message");
  const pContainer = document.getElementById("progressContainer");
  const pFill = document.getElementById("progressBarFill");
  const pPercent = document.getElementById("progressPercent");
  const pStatus = document.getElementById("progressStatus");
  const btn = document.getElementById("btn");
  
  if (msg) msg.style.display = "none";

  if (!file) {
    showStatusMessage("Please select file", "error");
    return;
  }

  if (pContainer) pContainer.style.display = "block";
  if (btn) btn.disabled = true;

  let progress = 0;
  if (pFill) pFill.style.width = "0%";
  if (pPercent) pPercent.innerText = "0%";
  if (pStatus) pStatus.innerText = "Uploading asset metadata...";

  const progressInterval = setInterval(() => {
    if (progress < 40) {
      progress += Math.floor(Math.random() * 8) + 4;
      if (pStatus) pStatus.innerText = "Uploading payload specifications...";
    } else if (progress < 85) {
      progress += Math.floor(Math.random() * 3) + 1;
      if (pStatus) pStatus.innerText = "Parsing test objects...";
    } else if (progress < 95) {
      progress += 1;
      if (pStatus) pStatus.innerText = "Compiling test blueprints...";
    }
    
    if (progress > 95) progress = 95;
    if (pFill) pFill.style.width = progress + "%";
    if (pPercent) pPercent.innerText = progress + "%";
  }, 150);

  const form = new FormData();
  form.append("file", file);

  try {
    const response = await fetch("/generate-ui", {
      method: "POST",
      body: form
    });

    clearInterval(progressInterval);
    if (pFill) pFill.style.width = "100%";
    if (pPercent) pPercent.innerText = "100%";
    if (pStatus) pStatus.innerText = "Generation complete!";

    setTimeout(async () => {
      if (pContainer) pContainer.style.display = "none";
      if (btn) btn.disabled = false;

      const contentType = response.headers.get("content-type");
      if (contentType && contentType.includes("application/json")) {
        const data = await response.json();

        if (!response.ok || data.success !== true) {
          showStatusMessage(data.message || "Generation Failed", "error");
          return;
        }

        showStatusMessage(data.message || "Generated Successfully 🚀", "success");

        const summary = document.getElementById("summary");
        if (summary) {
          summary.style.display = "block";
          const totalCases = (data.summary.positive || 0) + 
                              (data.summary.negative || 0) + 
                              (data.summary.boundary || 0) + 
                              (data.summary.security || 0);

          summary.innerHTML = `
            <div class="summary-card-v2">
              <div class="main-metric">
                <span class="metric-icon">🌐</span>
                <div class="metric-details">
                  <div class="metric-label">Total API Endpoints Identified</div>
                  <div class="metric-value">${data.summary.endpoints}</div>
                </div>
              </div>
              
              <div class="sub-breakdown">
                <span><b>${totalCases}</b> Total Test Cases</span> • 
                <span><b>${data.summary.positive}</b> Positive</span> • 
                <span><b>${data.summary.negative}</b> Negative</span> • 
                <span><b>${data.summary.security}</b> Security</span>
              </div>

              <div class="summary-actions-v2">
                <a href="/download/zip" class="download-btn-v2">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                    <polyline points="7 10 12 15 17 10"></polyline>
                    <line x1="12" y1="15" x2="12" y2="3"></line>
                  </svg>
                  Download Assets ZIP
                </a>
              </div>
            </div>
          `;
        }
      } else {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "api_outputs.zip";
        a.click();
        window.URL.revokeObjectURL(url);
        showStatusMessage("Download Started 🚀", "success");
      }
    }, 400);

  } catch (err) {
    console.error("Upload error details:", err);
    clearInterval(progressInterval);
    if (pContainer) pContainer.style.display = "none";
    if (btn) btn.disabled = false;
    showStatusMessage("Generation Failed", "error");
  }
}

// Handles smooth viewport shifting down to the preview element
function openAndScrollToPreview(title, text) {
  const preview = document.getElementById("preview");
  const previewTitle = document.getElementById("preview-title");
  const previewContent = document.getElementById("preview-content");

  if (!preview || !previewTitle || !previewContent) return;

  preview.style.display = "flex";
  previewTitle.innerText = title;
  previewContent.textContent = text;

  // Triggers viewport scrolling down a modest distance past the display card block
  setTimeout(() => {
    const yOffset = 120; 
    const yTarget = preview.getBoundingClientRect().top + window.pageYOffset - yOffset;
    window.scrollTo({ top: yTarget, behavior: "smooth" });
  }, 50);
}

function showSwagger() {
  const swaggerSample = `openapi: 3.0.0
info:
  title: User API
  version: 1.0.0
paths:
  /users:
    post:
      summary: Create User
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [username, email]
              properties:
                username: { type: string, example: "john_doe" }
                email: { type: string, example: "john@example.com" }
      responses:
        '201':
          description: Created`;
          
  openAndScrollToPreview("Sample Swagger Specification", swaggerSample);
}

function showPdf() {
  const pdfSample = `API SPECIFICATION SUMMARY
========================

ENDPOINT: POST /api/v1/auth/login
Content-Type: application/json

REQUEST BODY:
{
  "username": "string (Required)",
  "password": "string (Required, min 8 chars)"
}

RESPONSES:
- 200 OK: Authentication token dispatched.
- 401 Unauthorized: Invalid username/password.`;

  openAndScrollToPreview("Sample PDF Specification", pdfSample);
}

function closePreview() {
  const preview = document.getElementById("preview");
  if (preview) preview.style.display = "none";
}

function toggleFeedbackModal(show) {
  const modal = document.getElementById("feedbackModal");
  if (!modal) return;
  modal.style.display = show ? "flex" : "none";
  if (!show) {
    const form = document.getElementById("feedbackForm");
    if (form) form.reset();
    setRating(0);
  }
}

function setRating(rating) {
  selectedRating = rating;
  const stars = document.querySelectorAll(".rating-star");
  stars.forEach((star, index) => {
    if (index < rating) {
      star.classList.add("active");
    } else {
      star.classList.remove("active");
    }
  });
}

async function submitFeedback(event) {
  event.preventDefault();
  toggleFeedbackModal(false);
  showStatusMessage("Thank you for your feedback! ❤️", "success");
}