"""
Pydantic models for World Cup finals data
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class WorldCupFinal(BaseModel):
    """Model for a single World Cup final record"""
    year: int = Field(..., description="Year of the World Cup")
    winner: str = Field(..., description="Winning team")
    score: str = Field(..., description="Final score")
    runners_up: str = Field(..., description="Runner-up team")
    
    class Config:
        json_schema_extra = {
            "example": {
                "year": 2022,
                "winner": "Argentina",
                "score": "4–2",
                "runners_up": "France"
            }
        }


class WorldCupDataResponse(BaseModel):
    """Response model for World Cup data extraction"""
    success: bool = Field(..., description="Whether the operation was successful")
    data: List[WorldCupFinal] = Field(..., description="List of World Cup final records")
    message: str = Field(..., description="Response message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": [
                    {
                        "year": 2022,
                        "winner": "Argentina",
                        "score": "4–2",
                        "runners_up": "France"
                    }
                ],
                "message": "Successfully extracted 1 World Cup finals records"
            }
        }


class SheetsAppendRequest(BaseModel):
    """Request model for appending data to Google Sheets"""
    spreadsheet_id: str = Field(..., description="Google Sheets spreadsheet ID")
    sheet_name: str = Field(..., description="Name of the sheet to append data to")
    data: List[WorldCupFinal] = Field(..., description="Data to append")
    
    class Config:
        json_schema_extra = {
            "example": {
                "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
                "sheet_name": "Sheet1",
                "data": [
                    {
                        "year": 2022,
                        "winner": "Argentina",
                        "score": "4–2",
                        "runners_up": "France"
                    }
                ]
            }
        }


class ExtractAndAppendRequest(BaseModel):
    """Request model for extract and append operation"""
    spreadsheet_id: str = Field(..., description="Google Sheets spreadsheet ID")
    sheet_name: str = Field(..., description="Name of the sheet to append data to")
    limit: int = Field(10, description="Number of rows to extract", ge=1, le=50)
    
    class Config:
        json_schema_extra = {
            "example": {
                "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
                "sheet_name": "Sheet1",
                "limit": 10
            }
        }
