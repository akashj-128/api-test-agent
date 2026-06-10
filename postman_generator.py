import json

from payload_generator import (
    generate_positive_payload,
    generate_negative_payloads,
    generate_security_payloads,
    get_sample_value
)


def replace_path_params(
    endpoint,
    path_params
):

    updated = endpoint

    for param in path_params:

        updated = updated.replace(
            "{" + param + "}",
            "TEST_VALUE"
        )

    return updated


def get_expected_status(
    responses
):

    for code in [
        "200",
        "201",
        "202"
    ]:

        if code in responses:
            return code

    return "200"


def build_query_params(
    api
):

    query_params = []

    for param in api.get(
        "query_params",
        []
    ):

        sample_meta = {

            "type":
                param.get(
                    "type",
                    "string"
                ),

            "example":
                None,

            "enum":
                None,

            "format":
                None
        }

        query_params.append({

            "key":
                param[
                    "name"
                ],

            "value":
                str(
                    get_sample_value(
                        sample_meta
                    )
                )
        })

    return query_params


def build_request(
    method,
    endpoint,
    query_params,
    payload=None
):

    request = {

        "method":
            method,

        "header": [

            {

                "key":
                    "Content-Type",

                "value":
                    "application/json"
            }
        ],

        "url": {

            "raw":
                "{{base_url}}" +
                endpoint,

            "host": [
                "{{base_url}}"
            ],

            "path":
                endpoint
                .strip("/")
                .split("/"),

            "query":
                query_params
        }
    }

    if payload and method in [
        "POST",
        "PUT",
        "PATCH"
    ]:

        request[
            "body"
        ] = {

            "mode":
                "raw",

            "raw":
                json.dumps(
                    payload,
                    indent=4
                )
        }

    return request


def add_postman_tests(
    request_item,
    expected_status
):

    request_item[
        "event"
    ] = [

        {

            "listen":
                "test",

            "script": {

                "type":
                    "text/javascript",

                "exec": [

                    f"pm.test('Status {expected_status}', function () {{",

                    f"pm.response.to.have.status({expected_status});",

                    "});",

                    "",

                    "pm.test('Response Time', function () {",

                    "pm.expect(pm.response.responseTime).to.be.below(3000);",

                    "});",

                    "",

                    "pm.test('JSON Response', function () {",

                    "pm.response.to.be.json;",

                    "});"
                ]
            }
        }
    ]


def generate_postman_collection(
    api_details,
    output_file
):

    collection = {

        "info": {

            "name":
                "Generated API Collection",

            "schema":
                "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        },

        "item": [

            {
                "name":
                    "Positive",

                "item": []
            },

            {
                "name":
                    "Negative",

                "item": []
            },

            {
                "name":
                    "Security",

                "item": []
            }
        ]
    }

    for api in api_details:

        endpoint = replace_path_params(

            api[
                "endpoint"
            ],

            api.get(
                "path_params",
                []
            )
        )

        method = api[
            "method"
        ]

        expected_status = (

            get_expected_status(

                api.get(
                    "responses",
                    {}
                )
            )
        )

        query_params = (

            build_query_params(
                api
            )
        )

        # ==================
        # POSITIVE
        # ==================

        payload = {}

        if api[
            "field_metadata"
        ]:

            payload = (

                generate_positive_payload(

                    api[
                        "field_metadata"
                    ]
                )
            )

        positive = {

            "name":
                f"{method} {endpoint}",

            "request":

                build_request(

                    method,

                    endpoint,

                    query_params,

                    payload
                )
        }

        add_postman_tests(
            positive,
            expected_status
        )

        collection[
            "item"
        ][0]["item"].append(
            positive
        )

        # ==================
        # NEGATIVE
        # ==================

        negatives = (

            generate_negative_payloads(

                api[
                    "field_metadata"
                ]
            )
        )

        for tc in negatives:

            req = {

                "name":
                    tc[
                        "scenario"
                    ],

                "request":

                    build_request(

                        method,

                        endpoint,

                        query_params,

                        tc[
                            "payload"
                        ]
                    )
            }

            add_postman_tests(
                req,
                expected_status
            )

            collection[
                "item"
            ][1]["item"].append(
                req
            )

        # ==================
        # SECURITY
        # ==================

        security = (

            generate_security_payloads(

                api[
                    "field_metadata"
                ]
            )
        )

        for tc in security:

            req = {

                "name":
                    tc[
                        "scenario"
                    ],

                "request":

                    build_request(

                        method,

                        endpoint,

                        query_params,

                        tc[
                            "payload"
                        ]
                    )
            }

            add_postman_tests(
                req,
                expected_status
            )

            collection[
                "item"
            ][2]["item"].append(
                req
            )

    with open(
        output_file,
        "w"
    ) as f:

        json.dump(
            collection,
            f,
            indent=4
        )

    print(
        f"\nAdvanced Postman Collection Generated : {output_file}"
    )