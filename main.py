from parser import parse_swagger
from testcase_generator import generate_test_cases
from excel_export import export_excel
from payload_generator import (
    generate_positive_payload,
    generate_negative_payloads
)
from postman_generator import (
    generate_postman_collection
)

swagger_file = "swagger_v22.json"

api_details = parse_swagger(swagger_file)

print("\n===== RAW API DETAILS =====\n")

for api in api_details:

    print("\n====================")

    print(
        f"Endpoint : {api['endpoint']}"
    )

    print(
        f"Method : {api['method']}"
    )

    print(
        f"Field Metadata :"
    )

    for field, meta in api[
        "field_metadata"
    ].items():

        print(
            f"  {field} -> {meta}"
        )

    print(
        f"Path Params : {api['path_params']}"
    )

    print(
        f"Query Params : {api['query_params']}"
    )

    # ==========================
    # PAYLOAD GENERATION
    # ==========================

    if api["field_metadata"]:

        print(
            "\n===== POSITIVE PAYLOAD ====="
        )

        positive_payload = (
            generate_positive_payload(
                api["field_metadata"]
            )
        )

        print(
            positive_payload
        )

        print(
            "\n===== NEGATIVE PAYLOADS ====="
        )

        negative_payloads = (
            generate_negative_payloads(
                api["field_metadata"]
            )
        )

        for payload in negative_payloads:

            print(payload)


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
print(
    f"Responses : {api['responses']}"
)

print(
    "\nExcel Generated Successfully"
)