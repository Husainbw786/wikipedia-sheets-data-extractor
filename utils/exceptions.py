"""
Custom exceptions for the FIFA World Cup Finals API
"""
from typing import Optional, Dict, Any


class APIException(Exception):
    """Base API exception class"""
    
    def __init__(
        self, 
        message: str, 
        status_code: int = 500, 
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class WikipediaExtractionError(APIException):
    """Exception raised when Wikipedia data extraction fails"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Wikipedia extraction failed: {message}",
            status_code=500,
            details=details
        )


class GoogleSheetsError(APIException):
    """Exception raised when Google Sheets operations fail"""
    
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Google Sheets operation failed: {message}",
            status_code=status_code,
            details=details
        )


class ValidationError(APIException):
    """Exception raised when data validation fails"""
    
    def __init__(self, message: str, field: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        if field:
            details["field"] = field
            
        super().__init__(
            message=f"Validation error: {message}",
            status_code=400,
            details=details
        )


class AuthenticationError(APIException):
    """Exception raised when authentication fails"""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=401,
            details=details
        )


class RateLimitError(APIException):
    """Exception raised when rate limits are exceeded"""
    
    def __init__(self, message: str = "Rate limit exceeded", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=429,
            details=details
        )
