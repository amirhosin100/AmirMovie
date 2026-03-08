from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from drf_spectacular.types import OpenApiTypes

verify_view_schema = extend_schema(
    responses={
        200: OpenApiResponse(
            response={
                "type": "object",
                "properties": {
                    "reservation_id": {
                        "type": "string",
                    },
                    "detail": {
                        "type": "string",
                    }
                }
            }
        ),
        400: OpenApiResponse(
            response={
                "type": "object",
                "properties": {
                    "detail": {
                        "type": "string",
                    }
                }
            }
        )
    },
)
