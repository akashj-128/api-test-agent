const fileInput = document.getElementById("file");
const filenameDiv = document.getElementById("filename");
let messageTimeout;
let selectedRating = 0;

function showStatusMessage(text, type) {
    const msg = document.getElementById("message");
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

fileInput.addEventListener("change", function() {
    if (this.files.length) {
        filenameDiv.innerText = this.files[0].name;
        filenameDiv.style.display = "inline-block";
    } else {
        filenameDiv.innerText = "";
        filenameDiv.style.display = "none";
    }
});

async function uploadFile() {
    const file = document.getElementById("file").files[0];
    const loading = document.getElementById("loading");
    const msg = document.getElementById("message");
    const pContainer = document.getElementById("progressContainer");
    const pFill = document.getElementById("progressBarFill");
    const pPercent = document.getElementById("progressPercent");
    const pStatus = document.getElementById("progressStatus");
    const btn = document.getElementById("btn");
    
    msg.style.display = "none";

    if (!file) {
        showStatusMessage("Please select file", "error");
        return;
    }

    pContainer.style.display = "block";
    btn.disabled = true;
    let progress = 0;
    pFill.style.width = "0%";
    pPercent.innerText = "0%";
    pStatus.innerText = "Uploading asset metadata...";

    const progressInterval = setInterval(() => {
        if (progress < 40) {
            progress += Math.floor(Math.random() * 8) + 4;
            pStatus.innerText = "Uploading payload specification servers...";
        } else if (progress < 85) {
            progress += Math.floor(Math.random() * 3) + 1;
            pStatus.innerText = "Parsing and restructuring test objects...";
        } else if (progress < 95) {
            progress += 1;
            pStatus.innerText = "AI compiling test blueprints & zip assets...";
        }
        
        if (progress > 95) progress = 95;
        pFill.style.width = progress + "%";
        pPercent.innerText = progress + "%";
    }, 150);

    const form = new FormData();
    form.append("file", file);

    try {
        const response = await fetch("/generate-ui", {
            method: "POST",
            body: form
        });

        clearInterval(progressInterval);
        pFill.style.width = "100%";
        pPercent.innerText = "100%";
        pStatus.innerText = "Generation complete!";

        setTimeout(async () => {
            pContainer.style.display = "none";
            btn.disabled = false;

            if (response.headers.get("content-type")?.includes("application/json")) {
                const data = await response.json();
                showStatusMessage(data.message || "No API details found", "error");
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
        pContainer.style.display = "none";
        btn.disabled = false;
        showStatusMessage("Generation Failed", "error");
    }
}

function toggleFeedbackModal(show) {
    const modal = document.getElementById("feedbackModal");
    modal.style.display = show ? "flex" : "none";
    if (!show) {
        document.getElementById("feedbackForm").reset();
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
    const email = document.getElementById("feedbackEmail").value;
    const comments = document.getElementById("feedbackComments").value;
    
    toggleFeedbackModal(false);
    showStatusMessage("Thank you for your feedback! ❤️", "success");
}

function showSwagger() {
    document.getElementById("preview").style.display = "flex";
    document.getElementById("preview-title").innerText = "Swagger OpenAPI 3.0 (Sample)";
    document.getElementById("preview-content").textContent = `openapi: 3.0.3
info:
  title: User Management API
  version: 1.0.0
paths:
  /api/v1/users:
    post:
      summary: Create new enterprise account
      operationId: createUser
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [username, email, role]
              properties:
                username:
                  type: string
                  example: "john_doe"
                email:
                  type: string
                  format: email
                  example: "john.doe@example.com"
                role:
                  type: string
                  enum: [admin, member, guest]
                  example: "member"
      responses:
        '201':
          description: User created successfully
        '400':
          description: Validation or structural payload error`;
}

function showPdf() {
    document.getElementById("preview").style.display = "flex";
    document.getElementById("preview-title").innerText = "Parsed PDF Specification (Sample)";
    document.getElementById("preview-content").textContent = `==================================================
NEXTTEST AI - SYSTEM PARSED SPECIFICATION
==================================================

[ENDPOINT]
Method: POST
Path: /api/v1/auth/login

[HEADERS]
Content-Type: application/json
Accept: application/json

[REQUEST BODY SCHEMA]
{
  "identity_provider": "string (Required) -> Choose: 'custom' or 'oauth'",
  "credentials": {
    "user_id": "string (Required, UUID v4 format)",
    "secret_token": "string (Required, minLength: 8, alpha-numeric)"
  }
}

[EXPECTED STATUS CODES]
- 200 OK: Authentication successful, returns JWT bearer token object.
- 401 Unauthorized: Invalid secret token or deactivated user_id reference.
- 422 Unprocessable: Missing payload or incorrect data structures.`;
}

function closePreview() {
    document.getElementById("preview").style.display = "none";
}
