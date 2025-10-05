"""
FIFA World Cup Finals Data Extraction and Google Sheets Integration API
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import json
import time
from contextlib import asynccontextmanager

from services.wikipedia_extractor import WikipediaExtractor
from services.google_sheets_service import GoogleSheetsService
from models.world_cup_data import WorldCupFinal, WorldCupDataResponse
from utils.exceptions import APIException, ValidationError, WikipediaExtractionError, GoogleSheetsError
from utils.logger import setup_logger, log_api_request
from utils.validators import (
    validate_spreadsheet_id, validate_sheet_name, validate_extraction_limit,
    validate_access_token, validate_world_cup_data
)
from config import settings

# Initialize logger
logger = setup_logger("fifa_api", settings.LOG_LEVEL)

# Initialize services
wikipedia_extractor = WikipediaExtractor()
sheets_service = GoogleSheetsService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("🚀 Starting FIFA World Cup Finals API")
    logger.info(f"📋 Configuration: Host={settings.HOST}, Port={settings.PORT}, Debug={settings.DEBUG}")
    yield
    logger.info("👋 Shutting down FIFA World Cup Finals API")


app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)


# Custom exception handlers
@app.exception_handler(APIException)
async def api_exception_handler(request: Request, exc: APIException):
    """Handle custom API exceptions"""
    logger.error(f"API Exception: {exc.message} - Details: {exc.details}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.message,
            "details": exc.details,
            "timestamp": time.time()
        }
    )


@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Handle validation errors"""
    logger.warning(f"Validation Error: {exc.message} - Details: {exc.details}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.message,
            "details": exc.details,
            "timestamp": time.time()
        }
    )


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    log_api_request(
        logger, 
        request.method, 
        str(request.url.path), 
        response.status_code, 
        duration
    )
    
    return response


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "FIFA World Cup Finals Data Extraction API",
        "version": "1.0.0",
        "endpoints": {
            "extract_wikipedia_data": "/api/extract-wikipedia-data",
            "append_to_sheets": "/api/append-to-sheets",
            "extract_and_append": "/api/extract-and-append"
        }
    }


@app.get("/api/extract-wikipedia-data", response_model=WorldCupDataResponse)
async def extract_wikipedia_data(limit: int = 10):
    """
    Extract FIFA World Cup finals data from Wikipedia
    
    Args:
        limit: Number of rows to extract (default: 10, max: 50)
    
    Returns:
        WorldCupDataResponse: Extracted data with year, winner, score, runners_up
    """
    try:
        # Validate input
        limit = validate_extraction_limit(limit)
        
        logger.info(f"Starting Wikipedia data extraction with limit={limit}")
        start_time = time.time()
        
        # Extract data
        data = await wikipedia_extractor.extract_finals_data(limit=limit)
        
        duration = time.time() - start_time
        logger.info(f"Wikipedia extraction completed: {len(data)} records in {duration:.3f}s")
        
        return WorldCupDataResponse(
            success=True,
            data=data,
            message=f"Successfully extracted {len(data)} World Cup finals records"
        )
        
    except ValidationError:
        raise  # Re-raise validation errors
    except Exception as e:
        logger.error(f"Wikipedia extraction failed: {str(e)}")
        raise WikipediaExtractionError(str(e))


@app.post("/api/append-to-sheets")
async def append_to_sheets(request: dict):
    """
    Append World Cup finals data to Google Sheets
    
    Request body:
    {
        "spreadsheet_id": "string",
        "sheet_name": "string", 
        "data": [WorldCupFinal objects],
        "access_token": "string (optional)"
    }
    
    Returns:
        Success message with details
    """
    try:
        # Extract and validate parameters
        spreadsheet_id = validate_spreadsheet_id(request.get("spreadsheet_id", ""))
        sheet_name = validate_sheet_name(request.get("sheet_name", ""))
        data_raw = request.get("data", [])
        access_token = validate_access_token(request.get("access_token"))
        
        # Validate data
        validated_data = validate_world_cup_data(data_raw)
        
        logger.info(f"Starting Google Sheets append: {len(validated_data)} rows to {spreadsheet_id[:10]}...")
        start_time = time.time()
        
        # Convert to WorldCupFinal objects
        data = [WorldCupFinal(**item) for item in validated_data]
        
        # Append to sheets
        result = await sheets_service.append_data(
            spreadsheet_id=spreadsheet_id,
            sheet_name=sheet_name,
            data=data,
            access_token=access_token
        )
        
        duration = time.time() - start_time
        logger.info(f"Google Sheets append completed: {len(data)} rows in {duration:.3f}s")
        
        return {
            "success": True,
            "message": f"Successfully appended {len(data)} rows to Google Sheets",
            "details": result
        }
        
    except ValidationError:
        raise  # Re-raise validation errors
    except Exception as e:
        logger.error(f"Google Sheets append failed: {str(e)}")
        raise GoogleSheetsError(str(e))


@app.post("/api/extract-and-append")
async def extract_and_append(request: dict):
    """
    Extract data from Wikipedia and append to Google Sheets in one operation
    
    Request body:
    {
        "spreadsheet_id": "string",
        "sheet_name": "string",
        "limit": 10,
        "access_token": "string (optional)"
    }
    
    Returns:
        Success message with extraction and append details
    """
    try:
        # Extract and validate parameters
        spreadsheet_id = validate_spreadsheet_id(request.get("spreadsheet_id", ""))
        sheet_name = validate_sheet_name(request.get("sheet_name", ""))
        limit = validate_extraction_limit(request.get("limit", 10))
        access_token = validate_access_token(request.get("access_token"))
        
        logger.info(f"Starting extract-and-append operation: limit={limit}, spreadsheet={spreadsheet_id[:10]}...")
        operation_start = time.time()
        
        # Extract data from Wikipedia
        logger.info("Phase 1: Extracting data from Wikipedia...")
        extract_start = time.time()
        data = await wikipedia_extractor.extract_finals_data(limit=limit)
        extract_duration = time.time() - extract_start
        logger.info(f"Wikipedia extraction completed: {len(data)} records in {extract_duration:.3f}s")
        
        # Append to Google Sheets
        logger.info("Phase 2: Appending data to Google Sheets...")
        append_start = time.time()
        result = await sheets_service.append_data(
            spreadsheet_id=spreadsheet_id,
            sheet_name=sheet_name,
            data=data,
            access_token=access_token
        )
        append_duration = time.time() - append_start
        logger.info(f"Google Sheets append completed in {append_duration:.3f}s")
        
        total_duration = time.time() - operation_start
        logger.info(f"Extract-and-append operation completed in {total_duration:.3f}s")
        
        return {
            "success": True,
            "message": f"Successfully extracted {len(data)} rows and appended to Google Sheets",
            "extracted_data": [final.dict() for final in data],
            "sheets_result": result,
            "performance": {
                "extraction_time": extract_duration,
                "append_time": append_duration,
                "total_time": total_duration
            }
        }
        
    except ValidationError:
        raise  # Re-raise validation errors
    except Exception as e:
        logger.error(f"Extract-and-append operation failed: {str(e)}")
        raise APIException(f"Extract-and-append operation failed: {str(e)}")


@app.get("/api/sheets/request-details")
async def get_sheets_request_details(
    spreadsheet_id: str = "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
    sheet_name: str = "Sheet1"
):
    """
    Get detailed Google Sheets API request information for Postman testing
    
    Args:
        spreadsheet_id: Example spreadsheet ID
        sheet_name: Example sheet name
    
    Returns:
        Complete API request details including URL, headers, body, etc.
    """
    try:
        # Create sample data
        sample_data = [
            WorldCupFinal(year=2022, winner="Argentina", score="4–2", runners_up="France"),
            WorldCupFinal(year=2018, winner="France", score="4–2", runners_up="Croatia")
        ]
        
        request_details = sheets_service.get_api_request_details(
            spreadsheet_id=spreadsheet_id,
            sheet_name=sheet_name,
            data=sample_data
        )
        
        return request_details
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate request details: {str(e)}")


@app.get("/api/wikipedia/selectors")
async def get_wikipedia_selectors():
    """
    Get CSS selectors for extracting data from Wikipedia table
    Useful for frontend DOM path extraction
    
    Returns:
        CSS selector information for the World Cup finals table
    """
    try:
        selectors = wikipedia_extractor.get_table_selector()
        return selectors
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get selectors: {str(e)}")


@app.get("/api/oauth/setup")
async def get_oauth_setup():
    """
    Get instructions for setting up Google OAuth2 authentication
    
    Returns:
        Step-by-step OAuth setup instructions
    """
    try:
        instructions = sheets_service.get_oauth_setup_instructions()
        return instructions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get OAuth instructions: {str(e)}")


@app.post("/api/sheets/create")
async def create_spreadsheet(request: dict):
    """
    Create a new Google Spreadsheet
    
    Request body:
    {
        "title": "string",
        "access_token": "string (optional)"
    }
    
    Returns:
        Spreadsheet creation details
    """
    try:
        title = request.get("title", "FIFA World Cup Finals Data")
        access_token = request.get("access_token")
        
        result = await sheets_service.create_spreadsheet(
            title=title,
            access_token=access_token
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create spreadsheet: {str(e)}")


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "FIFA World Cup Finals API"}


@app.get("/api/docs/postman")
async def get_postman_collection():
    """
    Get Postman collection for testing the API
    
    Returns:
        Postman collection JSON
    """
    collection = {
        "info": {
            "name": "FIFA World Cup Finals API",
            "description": "API for extracting World Cup finals data and appending to Google Sheets",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        },
        "item": [
            {
                "name": "Extract Wikipedia Data",
                "request": {
                    "method": "GET",
                    "header": [],
                    "url": {
                        "raw": "{{base_url}}/api/extract-wikipedia-data?limit=10",
                        "host": ["{{base_url}}"],
                        "path": ["api", "extract-wikipedia-data"],
                        "query": [{"key": "limit", "value": "10"}]
                    }
                }
            },
            {
                "name": "Append to Google Sheets",
                "request": {
                    "method": "POST",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {
                        "mode": "raw",
                        "raw": json.dumps({
                            "spreadsheet_id": "YOUR_SPREADSHEET_ID",
                            "sheet_name": "Sheet1",
                            "access_token": "YOUR_ACCESS_TOKEN",
                            "data": [
                                {
                                    "year": 2022,
                                    "winner": "Argentina",
                                    "score": "4–2",
                                    "runners_up": "France"
                                }
                            ]
                        })
                    },
                    "url": {
                        "raw": "{{base_url}}/api/append-to-sheets",
                        "host": ["{{base_url}}"],
                        "path": ["api", "append-to-sheets"]
                    }
                }
            },
            {
                "name": "Extract and Append",
                "request": {
                    "method": "POST",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {
                        "mode": "raw",
                        "raw": json.dumps({
                            "spreadsheet_id": "YOUR_SPREADSHEET_ID",
                            "sheet_name": "Sheet1",
                            "limit": 10,
                            "access_token": "YOUR_ACCESS_TOKEN"
                        })
                    },
                    "url": {
                        "raw": "{{base_url}}/api/extract-and-append",
                        "host": ["{{base_url}}"],
                        "path": ["api", "extract-and-append"]
                    }
                }
            }
        ],
        "variable": [
            {
                "key": "base_url",
                "value": "http://localhost:8000"
            }
        ]
    }
    
    return collection


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
