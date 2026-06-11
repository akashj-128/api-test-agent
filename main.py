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

from payload_generator import (
    generate_positive_payload,
    generate_negative_payloads
)

import os


# ===========================
# INPUT FILE
# ===========================

input_file = (
    "swagger_v22.json"
)

# input_file = (
#     "swagger_v22.json"
# )


# ===========================
# FILE TYPE DETECTION
# ===========================

extension = (

    os.path.splitext(
        input_file
    )[1]

    .lower()
)


if extension == ".pdf":

    print(
        "\nUSING PDF PARSER\n"
    )

    api_details = (

        parse_pdf(
            input_file
        )
    )

elif extension == ".json":

    print(
        "\nUSING SWAGGER PARSER\n"
    )

    api_details = (

        parse_swagger(
            input_file
        )
    )

else:

    raise Exception(
        "Unsupported File"
    )


# ===========================
# PRINT
# ===========================

print(
    "\n===== RAW API DETAILS =====\n"
)

for api in api_details:

    print(
        "\n===================="
    )

    print(
        f"Endpoint : {api['endpoint']}"
    )

    print(
        f"Method : {api['method']}"
    )

    print(
        "Field Metadata :"
    )

    for field, meta in (

        api
        .get(
            "field_metadata",
            {}
        )
        .items()

    ):

        print(
            field,
            "->",
            meta
        )

    print(

        "Path Params :",

        api.get(
            "path_params",
            []
        )
    )

    print(

        "Query Params :",

        api.get(
            "query_params",
            []
        )
    )

    print(

        "Responses :",

        api.get(
            "responses",
            {}
        )
    )

    # ===========================
    # PAYLOAD
    # ===========================

    if api.get(
        "field_metadata"
    ):

        print(
            "\nPositive Payload"
        )

        print(

            generate_positive_payload(

                api[
                    "field_metadata"
                ]
            )
        )

        print(
            "\nNegative Payloads"
        )

        negatives = (

            generate_negative_payloads(

                api[
                    "field_metadata"
                ]
            )
        )

        for n in negatives:

            print(
                n
            )


# ===========================
# TEST CASES
# ===========================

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


# ===========================
# POSTMAN
# ===========================

generate_postman_collection(

    api_details,

    "outputs/postman_collection.json"
)


print(
    "\nCompleted Successfully"
)