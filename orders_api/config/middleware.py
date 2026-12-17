import logging
import json

logger = logging.getLogger(__name__)

class CustomMiddleware:

    sumTotal = 0

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        CustomMiddleware.sumTotal += 1

        logger.info(
            f"Request #{CustomMiddleware.sumTotal} | "
            f"Method: {request.method} | "
            f"Path: {request.path}"
        )

        response = self.get_response(request)

        cookie_data = {
            "method": request.method,
            "path": request.path,
            "request_count": CustomMiddleware.sumTotal
        }

        response.set_cookie(
            key="request_info",
            value=json.dumps(cookie_data),
            httponly=True,
            samesite="Lax",
            max_age=3600
        )

        return response