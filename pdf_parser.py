import pdfplumber
import re


# =====================================
# PDF TEXT EXTRACTION
# =====================================

def extract_pdf_text(
    file_path
):

    text = ""

    try:

        with pdfplumber.open(
            file_path
        ) as pdf:

            for page in pdf.pages:

                try:

                    page_text = (

                        page.extract_text()

                    )

                    if page_text:

                        text += (

                            page_text
                            +
                            "\n"
                        )

                except Exception as e:

                    print(
                        f"Page Error : {e}"
                    )

    except Exception as e:

        print(
            f"PDF Error : {e}"
        )

    return text


# =====================================
# FIELD METADATA
# =====================================

def create_field_metadata(
    dtype,
    required
):

    return {

        "type":
            dtype,

        "required":
            required,

        "description":
            "",

        "example":
            None,

        "enum":
            None,

        "pattern":
            None,

        "minLength":
            None,

        "maxLength":
            None,

        "format":
            None
    }


# =====================================
# API DETAILS EXTRACTION
# =====================================

def extract_api_details(
    text
):

    api_details = []

    current = None

    lines = [

        x.strip()

        for x in text.split(
            "\n"
        )

        if x.strip()
    ]

    i = 0

    while i < len(lines):

        line = lines[i]

        # ======================
        # METHOD + ENDPOINT
        # ======================

        endpoint = re.search(

            r"(GET|POST|PUT|PATCH|DELETE)\s+(/[^\s]+)",

            line,

            re.I
        )

        if endpoint:

            if current:

                api_details.append(
                    current
                )

            current = {

                "endpoint":
                    endpoint.group(
                        2
                    ),

                "method":
                    endpoint.group(
                        1
                    ).upper(),

                "field_metadata":
                    {},

                "path_params":
                    re.findall(
                        r"\{(.*?)\}",
                        endpoint.group(
                            2
                        )
                    ),

                "query_params":
                    [],

                "responses":
                    {}
            }

            i += 1

            continue

        # ======================
        # FIELD DETECTION
        # ======================

        field = None
        dtype = None
        required = False

        match = re.search(

            r"(\w+)\s+(STRING|INTEGER|NUMBER|BOOLEAN)\s*(REQUIRED)?",

            line,

            re.I
        )

        if match:

            field = (

                match.group(
                    1
                )
            )

            dtype = (

                match.group(
                    2
                ).lower()
            )

            required = bool(

                match.group(
                    3
                )
            )

        if field and current:

            current[
                "field_metadata"
            ][field] = (

                create_field_metadata(

                    dtype,

                    required
                )
            )

            i += 1

            continue

        # ======================
        # RESPONSE
        # ======================

        response = re.search(

            r"(\d{3})\s+(.*)",

            line
        )

        if (

            response
            and
            current
        ):

            current[
                "responses"
            ][

                response.group(
                    1
                )

            ] = {

                "description":

                    response.group(
                        2
                    )
            }

        i += 1

    if current:

        api_details.append(
            current
        )

    return api_details


# =====================================
# MAIN PARSER
# =====================================

def parse_pdf(
    file_path
):

    text = extract_pdf_text(
        file_path
    )

    if not text.strip():

        print(
            "\nNo text found inside PDF"
        )

        return []

    print(
        "\n===== RAW PDF TEXT =====\n"
    )

    print(
        text
    )

    api_details = (

        extract_api_details(
            text
        )
    )

    # Keep same structure as swagger

    for api in api_details:

        api.setdefault(
            "field_metadata",
            {}
        )

        api.setdefault(
            "path_params",
            []
        )

        api.setdefault(
            "query_params",
            []
        )

        api.setdefault(
            "responses",
            {}
        )

    return api_details