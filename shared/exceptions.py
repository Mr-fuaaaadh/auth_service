from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class CustomException(Exception):
    def __init__(self, message, status_code=status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def custom_exception_handler(exc, context):
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if isinstance(exc, CustomException):
        return Response(
            {'error': exc.message},
            status=exc.status_code
        )
    
    # Now add the HTTP status code to the response.
    if response is not None:
        response.data['status_code'] = response.status_code
        
        # Customize error message format
        if 'detail' in response.data:
            response.data['error'] = response.data['detail']
            del response.data['detail']
    
    return response