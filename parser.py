import json
import re


def resolve_ref(swagger, ref):

    ref_path = ref.replace(
        "#/",
        ""
    ).split("/")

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
        "r"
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

        for method, config in methods.items():

            field_metadata = {}

            query_params = []

            responses = {}

            # ==================================
            # REQUEST BODY
            # ==================================

            if "requestBody" in config:

                content = (

                    config[
                        "requestBody"
                    ]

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

                elif "properties" in schema:

                    properties = (

                        schema.get(
                            "properties",
                            {}
                        )
                    )

                    required_fields = (

                        schema.get(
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

            # ==================================
            # QUERY PARAMETERS
            # ==================================

            parameters = config.get(
                "parameters",
                []
            )

            for param in parameters:

                if param.get(
                    "in"
                ) == "query":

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

            # ==================================
            # RESPONSES
            # ==================================

            for status_code, response in config.get(
                "responses",
                {}
            ).items():

                responses[status_code] = {

                    "description":
                        response.get(
                            "description",
                            ""
                        )
                }

            # ==================================
            # FINAL OBJECT
            # ==================================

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