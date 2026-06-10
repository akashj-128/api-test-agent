def get_success_response(
    responses
):

    for code in [
        "200",
        "201",
        "202"
    ]:

        if code in responses:

            return (
                code,
                responses[code][
                    "description"
                ]
            )

    return (
        "200",
        "Success"
    )


def get_error_response(
    responses
):

    for code in [
        "400",
        "401",
        "403",
        "404",
        "409"
    ]:

        if code in responses:

            return (
                code,
                responses[code][
                    "description"
                ]
            )

    return (
        "400",
        "Validation Error"
    )


def generate_test_cases(
    api_details
):

    positive = []

    negative = []

    boundary = []

    security = []

    tc_no = 1

    for api in api_details:

        endpoint = api[
            "endpoint"
        ]

        responses = api.get(
            "responses",
            {}
        )

        success_status, success_response = (
            get_success_response(
                responses
            )
        )

        error_status, error_response = (
            get_error_response(
                responses
            )
        )

        # =====================
        # POSITIVE
        # =====================

        positive.append({

            "TC_ID":
                f"POS{tc_no:03}",

            "Endpoint":
                endpoint,

            "Scenario":
                "Valid Request",

            "Expected Status":
                success_status,

            "Expected Response":
                success_response
        })

        tc_no += 1

        # =====================
        # REQUIRED
        # =====================

        for field, meta in api[
            "field_metadata"
        ].items():

            if meta[
                "required"
            ]:

                negative.append({

                    "TC_ID":
                        f"NEG{tc_no:03}",

                    "Endpoint":
                        endpoint,

                    "Scenario":
                        f"Missing Required Field - {field}",

                    "Expected Status":
                        error_status,

                    "Expected Response":
                        error_response
                })

                tc_no += 1

        # =====================
        # QUERY PARAMS
        # =====================

        for query in api.get(
            "query_params",
            []
        ):

            if query[
                "required"
            ]:

                negative.append({

                    "TC_ID":
                        f"NEG{tc_no:03}",

                    "Endpoint":
                        endpoint,

                    "Scenario":
                        f"Missing Query Param - {query['name']}",

                    "Expected Status":
                        error_status,

                    "Expected Response":
                        error_response
                })

                tc_no += 1

        # =====================
        # PATH PARAMS
        # =====================

        for path in api.get(
            "path_params",
            []
        ):

            negative.append({

                "TC_ID":
                    f"NEG{tc_no:03}",

                "Endpoint":
                    endpoint,

                "Scenario":
                    f"Missing Path Param - {path}",

                "Expected Status":
                    error_status,

                "Expected Response":
                    error_response
            })

            tc_no += 1

        # =====================
        # SECURITY
        # =====================

        security.append({

            "TC_ID":
                f"SEC{tc_no:03}",

            "Endpoint":
                endpoint,

            "Scenario":
                "SQL Injection",

            "Expected Status":
                error_status,

            "Expected Response":
                error_response
        })

        tc_no += 1

    return (

        positive,

        negative,

        boundary,

        security
    )