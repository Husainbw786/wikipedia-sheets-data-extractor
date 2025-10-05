"""
Configuration settings for the FIFA World Cup Finals API
"""
import os
from typing import Optional


class Settings:
    """Application settings and configuration"""
    
    # API Configuration
    API_TITLE: str = "FIFA World Cup Finals API"
    API_DESCRIPTION: str = "Extract FIFA World Cup finals data from Wikipedia and append to Google Sheets"
    API_VERSION: str = "1.0.0"
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Wikipedia Configuration
    WIKIPEDIA_URL: str = "https://en.wikipedia.org/wiki/List_of_FIFA_World_Cup_finals"
    USER_AGENT: str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    
    # Google Sheets API Configuration
    GOOGLE_SHEETS_BASE_URL: str = "https://sheets.googleapis.com/v4/spreadsheets"
    GOOGLE_OAUTH_URL: str = "https://accounts.google.com/o/oauth2/v2/auth"
    GOOGLE_TOKEN_URL: str = "https://oauth2.googleapis.com/token"
    
    # Default Google Sheets Scopes
    GOOGLE_SCOPES: list = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    
    # Rate Limiting
    MAX_EXTRACTION_LIMIT: int = 50
    DEFAULT_EXTRACTION_LIMIT: int = 10
    
    # CORS Configuration
    CORS_ORIGINS: list = ["*"]  # In production, specify exact origins
    CORS_METHODS: list = ["*"]
    CORS_HEADERS: list = ["*"]
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Optional Environment Variables
    GOOGLE_CLIENT_ID: Optional[str] = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET: Optional[str] = os.getenv("GOOGLE_CLIENT_SECRET")
    GOOGLE_REDIRECT_URI: Optional[str] = os.getenv("GOOGLE_REDIRECT_URI")


# Create settings instance
settings = Settings()


def get_google_oauth_url(client_id: str, redirect_uri: str, state: str = None) -> str:
    """
    Generate Google OAuth2 authorization URL
    
    Args:
        client_id: Google OAuth2 client ID
        redirect_uri: Redirect URI after authorization
        state: Optional state parameter for security
        
    Returns:
        Complete OAuth2 authorization URL
    """
    scopes = " ".join(settings.GOOGLE_SCOPES)
    
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scopes,
        "response_type": "code",
        "access_type": "offline",
        "prompt": "consent"
    }
    
    if state:
        params["state"] = state
    
    query_string = "&".join([f"{k}={v}" for k, v in params.items()])
    return f"{settings.GOOGLE_OAUTH_URL}?{query_string}"


def validate_environment() -> dict:
    """
    Validate environment configuration
    
    Returns:
        Dict with validation results
    """
    issues = []
    warnings = []
    
    # Check optional but recommended environment variables
    if not settings.GOOGLE_CLIENT_ID:
        warnings.append("GOOGLE_CLIENT_ID not set - OAuth2 flow will require manual token input")
    
    if not settings.GOOGLE_CLIENT_SECRET:
        warnings.append("GOOGLE_CLIENT_SECRET not set - OAuth2 flow will require manual token input")
    
    if not settings.GOOGLE_REDIRECT_URI:
        warnings.append("GOOGLE_REDIRECT_URI not set - OAuth2 flow will require manual configuration")
    
    # Check for potential issues
    if settings.DEBUG and settings.HOST == "0.0.0.0":
        warnings.append("Running in DEBUG mode with public host - ensure this is intentional")
    
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "settings_summary": {
            "host": settings.HOST,
            "port": settings.PORT,
            "debug": settings.DEBUG,
            "max_extraction_limit": settings.MAX_EXTRACTION_LIMIT
        }
    }
