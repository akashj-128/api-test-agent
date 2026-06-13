import json
import re


def resolve_ref(
    swagger,
    ref
):

    ref_path = (

        ref
        .replace(
            "#/",
            ""
        )
        .split("/")
    )

    obj = swagger

    for part in ref_path:

        obj = obj[part]

    return obj


def extract_path_params(
    endpoint
):

    return re.findall(

        r"\{(.*?)\}",

        endpoint
    )


def build_field_metadata(

    properties,

    required_fields

):

    metadata = {}

    for field, details in properties.items():

        metadata[field] = {

            "type":
                details.get(
                    "type",
                    "unknown"
                ),

            "required":
                field in required_fields,

            "description":
                details.get(
                    "description",
                    ""
                ),

            "example":
                details.get(
                    "example",
                    None
                ),

            "enum":
                details.get(
                    "enum",
                    None
                ),

            "pattern":
                details.get(
                    "pattern",
                    None
                ),

            "minLength":
                details.get(
                    "minLength",
                    None
                ),

            "maxLength":
                details.get(
                    "maxLength",
                    None
                ),

            "format":
                details.get(
                    "format",
                    None
                )
        }

    return metadata


def parse_swagger(
    file_path
):

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        swagger = json.load(
            file
        )

    api_details = []

    paths = swagger.get(
        "paths",
        {}
    )

    for endpoint, methods in paths.items():

        if not isinstance(
            methods,
            dict
        ):
            continue

        for method, config in methods.items():

            if not isinstance(
                config,
                dict
            ):
                continue

            field_metadata = {}

            query_params = []

            responses = {}

            # ======================
            # REQUEST BODY
            # ======================

            request_body = config.get(
                "requestBody",
                {}
            )

            if isinstance(
                request_body,
                dict
            ):

                content = (

                    request_body
                    .get(
                        "content",
                        {}
                    )
                    .get(
                        "application/json",
                        {}
                    )
                )

                schema = content.get(
                    "schema",
                    {}
                )

                if "$ref" in schema:

                    schema_obj = resolve_ref(

                        swagger,

                        schema["$ref"]
                    )

                    properties = (

                        schema_obj.get(
                            "properties",
                            {}
                        )
                    )

                    required_fields = (

                        schema_obj.get(
                            "required",
                            []
                        )
                    )

                    field_metadata = (

                        build_field_metadata(

                            properties,

                            required_fields
                        )
                    )

                elif isinstance(
                    schema,
                    dict
                ):

                    field_metadata = (

                        build_field_metadata(

                            schema.get(
                                "properties",
                                {}
                            ),

                            schema.get(
                                "required",
                                []
                            )
                        )
                    )

            # ======================
            # QUERY PARAMETERS
            # ======================

            parameters = config.get(
                "parameters",
                []
            )

            if isinstance(
                parameters,
                list
            ):

                for param in parameters:

                    if (

                        isinstance(
                            param,
                            dict
                        )

                        and

                        param.get(
                            "in"
                        )

                        ==

                        "query"

                    ):

                        query_params.append({

                            "name":

                            param.get(
                                "name"
                            ),

                            "required":

                            param.get(
                                "required",
                                False
                            ),

                            "type":

                            param.get(
                                "schema",
                                {}
                            ).get(
                                "type",
                                "unknown"
                            )
                        })

            # ======================
            # RESPONSES
            # ======================

            raw_responses = config.get(
                "responses",
                {}
            )

            if isinstance(
                raw_responses,
                dict
            ):

                for status_code, response in raw_responses.items():

                    if isinstance(
                        response,
                        dict
                    ):

                        responses[

                            status_code

                        ] = {

                            "description":

                            response.get(
                                "description",
                                ""
                            )
                        }

            # ======================
            # FINAL OUTPUT
            # ======================

            api_details.append({

                "endpoint":
                    endpoint,

                "method":
                    method.upper(),

                "field_metadata":
                    field_metadata,

                "path_params":
                    extract_path_params(
                        endpoint
                    ),

                "query_params":
                    query_params,

                "responses":
                    responses
            })

    return api_details