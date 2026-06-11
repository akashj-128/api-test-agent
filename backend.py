from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Request
)

from fastapi.responses import (
    FileResponse
)

from fastapi.templating import (
    Jinja2Templates
)

import shutil
import os

from parser import parse_swagger
from pdf_parser import parse_pdf

from testcase_generator import (
    generate_test_cases
)

from excel_export import (
    export_excel
)

from postman_generator import (
    generate_postman_collection
)


# ==========================
# APP
# ==========================

app = FastAPI()

templates = Jinja2Templates(
    directory="templates"
)


# ==========================
# HOME
# ==========================

@app.get("/")
def home():

    return {

        "message":

        "API Agent Running"
    }

# ==========================
# UI PAGE
# ==========================

@app.get(
    "/ui"
)

async def ui(

    request: Request

):

    return templates.TemplateResponse(

        request,

        "index.html"
    )

# ==========================
# GENERATE
# ==========================

@app.post(
    "/generate"
)

async def generate(

    file: UploadFile = File(...)

):

    os.makedirs(
        "uploads",
        exist_ok=True
    )

    os.makedirs(
        "outputs",
        exist_ok=True
    )

    upload_path = (

        "uploads/"
        +
        file.filename
    )

    with open(

        upload_path,

        "wb"

    ) as buffer:

        shutil.copyfileobj(

            file.file,

            buffer
        )

    # ==================
    # PARSER
    # ==================

    if file.filename.endswith(
        ".json"
    ):

        api_details = (

            parse_swagger(
                upload_path
            )
        )

    elif file.filename.endswith(
        ".pdf"
    ):

        api_details = (

            parse_pdf(
                upload_path
            )
        )

    else:

        return {

            "error":

            "Only PDF/JSON supported"
        }

    # ==================
    # GENERATE
    # ==================

    positive, negative, boundary, security = (

        generate_test_cases(
            api_details
        )
    )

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

    return {

        "message":

        "Generated Successfully",

        "download_excel":

        "http://127.0.0.1:8000/download/excel",

        "download_postman":

        "http://127.0.0.1:8000/download/postman"
    }


# ==========================
# GENERATE UI
# ==========================

@app.post(
    "/generate-ui"
)

async def generate_ui(

    file: UploadFile = File(...)

):

    return await generate(
        file
    )


# ==========================
# DOWNLOAD EXCEL
# ==========================

@app.get(
    "/download/excel"
)

def download_excel():

    return FileResponse(

        path=

        "outputs/api_test_cases.xlsx",

        filename=

        "api_test_cases.xlsx"
    )


# ==========================
# DOWNLOAD POSTMAN
# ==========================

@app.get(
    "/download/postman"
)

def download_postman():

    return FileResponse(

        path=

        "outputs/postman_collection.json",

        filename=

        "postman_collection.json"
    )