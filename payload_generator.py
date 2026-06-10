def get_sample_value(meta):

    # ==================================
    # Example Value from Swagger
    # ==================================

    if meta.get("example") is not None:

        return meta["example"]

    # ==================================
    # Enum Support
    # ==================================

    if meta.get("enum"):

        return meta["enum"][0]

    # ==================================
    # Format Support
    # ==================================

    field_format = meta.get("format")

    if field_format == "email":

        return "test@example.com"

    elif field_format == "date":

        return "2025-01-01"

    elif field_format == "date-time":

        return "2025-01-01T10:00:00Z"

    elif field_format == "uuid":

        return "123e4567-e89b-12d3-a456-426614174000"

    # ==================================
    # Datatype Based Fallback
    # ==================================

    field_type = meta.get(
        "type",
        "string"
    )

    if field_type == "string":

        return "TEST_VALUE"

    elif field_type == "integer":

        return 1

    elif field_type == "number":

        return 100.50

    elif field_type == "boolean":

        return True

    elif field_type == "array":

        return []

    elif field_type == "object":

        return {}

    return "UNKNOWN"


def generate_positive_payload(
    field_metadata
):

    payload = {}

    for field, meta in field_metadata.items():

        payload[field] = (
            get_sample_value(meta)
        )

    return payload


def generate_negative_payloads(
    field_metadata
):

    payloads = []

    # ==================================
    # Missing Required Fields
    # ==================================

    for field, meta in field_metadata.items():

        if meta.get("required"):

            payload = {}

            for f, m in field_metadata.items():

                payload[f] = (
                    get_sample_value(m)
                )

            del payload[field]

            payloads.append({

                "scenario":
                    f"Missing Required Field - {field}",

                "payload":
                    payload
            })

    # ==================================
    # Null Required Fields
    # ==================================

    for field, meta in field_metadata.items():

        if meta.get("required"):

            payload = {}

            for f, m in field_metadata.items():

                payload[f] = (
                    get_sample_value(m)
                )

            payload[field] = None

            payloads.append({

                "scenario":
                    f"Null Value - {field}",

                "payload":
                    payload
            })

    return payloads

def generate_security_payloads(
    field_metadata
):

    payloads = []

    attacks = [

        "<script>alert(1)</script>",

        "' OR 1=1 --",

        "../../../etc/passwd"
    ]

    for attack in attacks:

        payload = {}

        injected = False

        for field, meta in field_metadata.items():

            value = get_sample_value(
                meta
            )

            # inject once into first string field

            if (

                meta.get(
                    "type"
                )

                ==

                "string"

                and

                not injected
            ):

                value = attack

                injected = True

            payload[
                field
            ] = value

        payloads.append({

            "scenario":
                attack,

            "payload":
                payload
        })

    return payloads


def generate_boundary_payloads(
    field_metadata
):

    payloads = []

    for field, meta in field_metadata.items():

        payload = {}

        for f, m in field_metadata.items():

            payload[f] = (

                get_sample_value(
                    m
                )
            )

        field_type = meta.get(
            "type"
        )

        if field_type == "string":

            payload[field] = ""

        elif field_type == "integer":

            payload[field] = -1

        elif field_type == "number":

            payload[field] = -999

        elif field_type == "boolean":

            payload[field] = "INVALID"

        payloads.append({

            "scenario":
                f"Boundary Validation - {field}",

            "payload":
                payload
        })

    return payloads

def generate_security_payloads(
    field_metadata
):

    payloads = []

    attack_patterns = [

        {
            "name":
                "XSS",

            "value":
                "<script>alert(1)</script>"
        },

        {
            "name":
                "SQL Injection",

            "value":
                "' OR 1=1 --"
        },

        {
            "name":
                "Path Traversal",

            "value":
                "../../../etc/passwd"
        }
    ]

    for attack in attack_patterns:

        payload = {}

        injected = False

        for field, meta in field_metadata.items():

            value = (
                get_sample_value(
                    meta
                )
            )

            # inject only into first compatible field

            if (

                meta.get(
                    "type"
                )

                ==

                "string"

                and

                not injected
            ):

                value = attack[
                    "value"
                ]

                injected = True

            payload[
                field
            ] = value

        payloads.append({

            "scenario":
                attack[
                    "name"
                ],

            "payload":
                payload
        })

    return payloads