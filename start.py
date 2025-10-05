#!/usr/bin/env python3
"""
Startup script for FIFA World Cup Finals API
"""
import uvicorn
import sys
import os
from config import settings, validate_environment


def print_banner():
    """Print startup banner"""
    banner = """
    ⚽ FIFA World Cup Finals API ⚽
    ================================
    
    Extract World Cup finals data from Wikipedia
    and append to Google Sheets via API
    
    Version: 1.0.0
    """
    print(banner)


def check_environment():
    """Check and validate environment"""
    print("🔍 Checking environment configuration...")
    
    validation = validate_environment()
    
    if validation["warnings"]:
        print("\n⚠️  Warnings:")
        for warning in validation["warnings"]:
            print(f"   - {warning}")
    
    if validation["issues"]:
        print("\n❌ Issues:")
        for issue in validation["issues"]:
            print(f"   - {issue}")
        print("\nPlease fix the issues above before starting the server.")
        return False
    
    print("✅ Environment validation passed")
    
    # Print settings summary
    summary = validation["settings_summary"]
    print(f"\n📋 Configuration:")
    print(f"   - Host: {summary['host']}")
    print(f"   - Port: {summary['port']}")
    print(f"   - Debug: {summary['debug']}")
    print(f"   - Max extraction limit: {summary['max_extraction_limit']}")
    
    return True


def print_endpoints():
    """Print available endpoints"""
    endpoints = [
        ("GET", "/", "API information and available endpoints"),
        ("GET", "/docs", "Interactive API documentation (Swagger UI)"),
        ("GET", "/redoc", "Alternative API documentation (ReDoc)"),
        ("GET", "/api/health", "Health check endpoint"),
        ("GET", "/api/extract-wikipedia-data", "Extract World Cup finals data from Wikipedia"),
        ("POST", "/api/append-to-sheets", "Append data to Google Sheets"),
        ("POST", "/api/extract-and-append", "Extract and append in one operation"),
        ("GET", "/api/sheets/request-details", "Get Google Sheets API request details"),
        ("GET", "/api/wikipedia/selectors", "Get CSS selectors for Wikipedia table"),
        ("GET", "/api/oauth/setup", "Get OAuth2 setup instructions"),
        ("GET", "/api/docs/postman", "Get Postman collection for testing")
    ]
    
    print("\n🌐 Available Endpoints:")
    print("=" * 60)
    for method, path, description in endpoints:
        print(f"   {method:4} {path:30} - {description}")


def main():
    """Main startup function"""
    print_banner()
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Print endpoints
    print_endpoints()
    
    # Print access URLs
    base_url = f"http://{settings.HOST}:{settings.PORT}"
    print(f"\n🚀 Starting server...")
    print(f"   Base URL: {base_url}")
    print(f"   API Docs: {base_url}/docs")
    print(f"   Health Check: {base_url}/api/health")
    
    print(f"\n💡 Quick Test:")
    print(f"   curl {base_url}/api/extract-wikipedia-data?limit=5")
    
    print(f"\n🛠️  For testing:")
    print(f"   python test_api.py")
    
    print("\n" + "=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    # Start the server
    try:
        uvicorn.run(
            "main:app",
            host=settings.HOST,
            port=settings.PORT,
            reload=settings.DEBUG,
            log_level=settings.LOG_LEVEL.lower()
        )
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
