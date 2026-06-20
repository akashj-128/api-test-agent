import os
import shutil
import zipfile

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from excel_export import export_excel
from parser import parse_swagger
from pdf_parser import parse_pdf
from postman_generator import generate_postman_collection
from testcase_generator import generate_test_cases

# ==========================
# APP SETUP
# ==========================

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ==========================
# HOME
# ==========================

@app.get("/")
def home():
    return {"message": "NextTest AI Running"}


# ==========================
# UI
# ==========================

@app.get("/ui")
async def ui(request: Request):
    return templates.TemplateResponse(request, "index.html")


# ==========================
# HELPER: CREATE ZIP
# ==========================

def create_zip():
    zip_path = "outputs/api_outputs.zip"

    with zipfile.ZipFile(zip_path, "w") as zipf:
        zipf.write(
            "outputs/api_test_cases.xlsx", 
            arcname="api_test_cases.xlsx"
        )
        zipf.write(
            "outputs/postman_collection.json", 
            arcname="postman_collection.json"
        )

    return zip_path


# ==========================
# GENERATE CORE
# ==========================

@app.post("/generate")
async def generate(file: UploadFile = File(...)):
    try:
        os.makedirs("uploads", exist_ok=True)
        os.makedirs("outputs", exist_ok=True)

        upload_path = f"uploads/{file.filename}"

        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # FILE VALIDATION
        if not (file.filename.endswith(".json") or file.filename.endswith(".pdf")):
            return {
                "success": False,
                "message": "Only PDF/JSON supported"
            }

        # CHOOSE PARSER
        if file.filename.endswith(".json"):
            api_details = parse_swagger(upload_path)
        else:
            api_details = parse_pdf(upload_path)

        # EMPTY CHECK
        if not api_details:
            return {
                "success": False,
                "message": "No API details found"
            }

        # GENERATION LOGIC
        positive, negative, boundary, security = generate_test_cases(api_details)

        export_excel(
            positive,
            negative,
            boundary,
            security,
            "outputs/api_test_cases.xlsx"
        )

        generate_postman_collection(
            api_details,
            "outputs/postman_collection.json"
        )

        zip_file = create_zip()

        return {
            "success": True,
            "message": "Generated Successfully 🚀",
            "zip": zip_file,
            "summary": {
                "endpoints": len(api_details),
                "positive": len(positive),
                "negative": len(negative),
                "boundary": len(boundary),
                "security": len(security)
            }
        }

    except Exception as e:
        print(f"Error during generation: {e}")
        return {
            "success": False,
            "message": str(e)
        }


# ==========================
# GENERATE FOR UI
# ==========================

@app.post("/generate-ui")
async def generate_ui(file: UploadFile = File(...)):
    result = await generate(file)
    return result


# ==========================
# DOWNLOAD ENDPOINTS
# ==========================

@app.get("/download/zip")
def download_zip():
    return FileResponse(
        path="outputs/api_outputs.zip",
        filename="api_outputs.zip"
    )


@app.get("/download/excel")
def download_excel():
    return FileResponse(
        path="outputs/api_test_cases.xlsx",
        filename="api_test_cases.xlsx"
    )


@app.get("/download/postman")
def download_postman():
    return FileResponse(
        path="outputs/postman_collection.json",
        filename="postman_collection.json"
    )