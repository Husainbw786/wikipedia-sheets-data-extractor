"""
Validation utilities for the FIFA World Cup Finals API
"""
import re
from typing import Optional, List, Dict, Any
from utils.exceptions import ValidationError


def validate_spreadsheet_id(spreadsheet_id: str) -> str:
    """
    Validate Google Sheets spreadsheet ID format
    
    Args:
        spreadsheet_id: The spreadsheet ID to validate
        
    Returns:
        The validated spreadsheet ID
        
    Raises:
        ValidationError: If the spreadsheet ID format is invalid
    """
    if not spreadsheet_id:
        raise ValidationError("Spreadsheet ID is required", field="spreadsheet_id")
    
    # Google Sheets ID pattern: alphanumeric characters, hyphens, underscores
    # Typical length: 44 characters
    pattern = r'^[a-zA-Z0-9_-]{10,100}$'
    
    if not re.match(pattern, spreadsheet_id):
        raise ValidationError(
            "Invalid spreadsheet ID format. Must be alphanumeric with hyphens/underscores, 10-100 characters",
            field="spreadsheet_id"
        )
    
    return spreadsheet_id


def validate_sheet_name(sheet_name: str) -> str:
    """
    Validate Google Sheets sheet name
    
    Args:
        sheet_name: The sheet name to validate
        
    Returns:
        The validated sheet name
        
    Raises:
        ValidationError: If the sheet name is invalid
    """
    if not sheet_name:
        raise ValidationError("Sheet name is required", field="sheet_name")
    
    if len(sheet_name) > 100:
        raise ValidationError("Sheet name must be 100 characters or less", field="sheet_name")
    
    # Check for invalid characters (Google Sheets restrictions)
    invalid_chars = ['[', ']', '*', '?', ':', '\\', '/', "'"]
    for char in invalid_chars:
        if char in sheet_name:
            raise ValidationError(
                f"Sheet name cannot contain '{char}'",
                field="sheet_name"
            )
    
    return sheet_name


def validate_extraction_limit(limit: int) -> int:
    """
    Validate extraction limit parameter
    
    Args:
        limit: The limit to validate
        
    Returns:
        The validated limit
        
    Raises:
        ValidationError: If the limit is invalid
    """
    if not isinstance(limit, int):
        raise ValidationError("Limit must be an integer", field="limit")
    
    if limit < 1:
        raise ValidationError("Limit must be at least 1", field="limit")
    
    if limit > 50:
        raise ValidationError("Limit cannot exceed 50", field="limit")
    
    return limit


def validate_access_token(access_token: Optional[str]) -> Optional[str]:
    """
    Validate Google OAuth2 access token format
    
    Args:
        access_token: The access token to validate
        
    Returns:
        The validated access token or None
        
    Raises:
        ValidationError: If the access token format is invalid
    """
    if not access_token:
        return None
    
    # Basic validation - OAuth2 tokens are typically base64-like strings
    if len(access_token) < 10:
        raise ValidationError("Access token appears to be too short", field="access_token")
    
    if len(access_token) > 2048:
        raise ValidationError("Access token appears to be too long", field="access_token")
    
    # Check for obviously invalid tokens
    if access_token in ["YOUR_ACCESS_TOKEN_HERE", "your_token_here", "token"]:
        raise ValidationError("Please provide a valid access token", field="access_token")
    
    return access_token


def validate_year(year: int) -> int:
    """
    Validate World Cup year
    
    Args:
        year: The year to validate
        
    Returns:
        The validated year
        
    Raises:
        ValidationError: If the year is invalid
    """
    if not isinstance(year, int):
        raise ValidationError("Year must be an integer", field="year")
    
    if year < 1930:
        raise ValidationError("World Cup started in 1930", field="year")
    
    if year > 2030:
        raise ValidationError("Year cannot be in the far future", field="year")
    
    # World Cup is held every 4 years starting from 1930 (except 1942, 1946)
    if year not in [1942, 1946]:  # War years exception
        if (year - 1930) % 4 != 0:
            raise ValidationError("World Cup is held every 4 years starting from 1930", field="year")
    
    return year


def validate_team_name(team_name: str, field_name: str = "team") -> str:
    """
    Validate team name
    
    Args:
        team_name: The team name to validate
        field_name: The field name for error reporting
        
    Returns:
        The validated team name
        
    Raises:
        ValidationError: If the team name is invalid
    """
    if not team_name:
        raise ValidationError(f"{field_name.title()} name is required", field=field_name)
    
    if len(team_name) > 50:
        raise ValidationError(f"{field_name.title()} name must be 50 characters or less", field=field_name)
    
    # Basic sanitization - remove excessive whitespace
    team_name = re.sub(r'\s+', ' ', team_name.strip())
    
    return team_name


def validate_score(score: str) -> str:
    """
    Validate World Cup final score format
    
    Args:
        score: The score to validate
        
    Returns:
        The validated score
        
    Raises:
        ValidationError: If the score format is invalid
    """
    if not score:
        raise ValidationError("Score is required", field="score")
    
    # Score pattern: number-dash-number (e.g., "4–2", "3-1")
    pattern = r'^\d+[–\-]\d+$'
    
    if not re.match(pattern, score):
        raise ValidationError(
            "Score must be in format 'X–Y' or 'X-Y' where X and Y are numbers",
            field="score"
        )
    
    # Normalize dash character
    score = score.replace('-', '–')
    
    return score


def validate_world_cup_data(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Validate a list of World Cup final data
    
    Args:
        data: List of World Cup final records
        
    Returns:
        The validated data
        
    Raises:
        ValidationError: If any record is invalid
    """
    if not data:
        raise ValidationError("Data list cannot be empty")
    
    if len(data) > 50:
        raise ValidationError("Cannot process more than 50 records at once")
    
    validated_data = []
    
    for i, record in enumerate(data):
        try:
            validated_record = {
                "year": validate_year(record.get("year")),
                "winner": validate_team_name(record.get("winner", ""), "winner"),
                "score": validate_score(record.get("score", "")),
                "runners_up": validate_team_name(record.get("runners_up", ""), "runners_up")
            }
            validated_data.append(validated_record)
            
        except ValidationError as e:
            raise ValidationError(
                f"Record {i+1}: {e.message}",
                details={"record_index": i, "original_error": e.details}
            )
    
    return validated_data


def sanitize_string(value: str, max_length: int = 255) -> str:
    """
    Sanitize string input
    
    Args:
        value: String to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        value = str(value)
    
    # Remove control characters and excessive whitespace
    value = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', value)
    value = re.sub(r'\s+', ' ', value.strip())
    
    # Truncate if too long
    if len(value) > max_length:
        value = value[:max_length].strip()
    
    return value
