# FIFA World Cup Finals API - Complete Documentation

## Overview

This API provides endpoints to extract FIFA World Cup finals data from Wikipedia and append it to Google Sheets. It's designed to fulfill the requirements of extracting the first 10 rows from the "List of FIFA World Cup finals" Wikipedia table and integrating with Google Sheets API.

## Base URL

```
http://localhost:8000
```

## Authentication

The API uses Google OAuth2 for Google Sheets operations. You need to:

1. Set up Google Cloud Console project
2. Enable Google Sheets API and Google Drive API
3. Create OAuth2 credentials
4. Obtain access tokens

## API Endpoints

### 1. Root Endpoint

**GET** `/`

Returns API information and available endpoints.

**Response:**
```json
{
  "message": "FIFA World Cup Finals Data Extraction API",
  "version": "1.0.0",
  "endpoints": {
    "extract_wikipedia_data": "/api/extract-wikipedia-data",
    "append_to_sheets": "/api/append-to-sheets",
    "extract_and_append": "/api/extract-and-append"
  }
}
```

### 2. Extract Wikipedia Data

**GET** `/api/extract-wikipedia-data`

Extracts FIFA World Cup finals data from Wikipedia.

**Query Parameters:**
- `limit` (optional): Number of rows to extract (1-50, default: 10)

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/extract-wikipedia-data?limit=5"
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "year": 2022,
      "winner": "Argentina",
      "score": "4–2",
      "runners_up": "France"
    },
    {
      "year": 2018,
      "winner": "France",
      "score": "4–2",
      "runners_up": "Croatia"
    }
  ],
  "message": "Successfully extracted 2 World Cup finals records"
}
```

### 3. Append to Google Sheets

**POST** `/api/append-to-sheets`

Appends World Cup finals data to Google Sheets.

**Request Body:**
```json
{
  "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
  "sheet_name": "Sheet1",
  "access_token": "ya29.a0AfH6SMC...",
  "data": [
    {
      "year": 2022,
      "winner": "Argentina",
      "score": "4–2",
      "runners_up": "France"
    }
  ]
}
```

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/append-to-sheets" \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully appended 1 rows to Google Sheets",
  "details": {
    "success": true,
    "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
    "sheet_name": "Sheet1",
    "rows_added": 1,
    "updated_range": "Sheet1!A2:D2",
    "updated_rows": 1,
    "updated_columns": 4,
    "updated_cells": 4
  }
}
```

### 4. Extract and Append (Combined Operation)

**POST** `/api/extract-and-append`

Extracts data from Wikipedia and appends to Google Sheets in one operation.

**Request Body:**
```json
{
  "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
  "sheet_name": "Sheet1",
  "limit": 10,
  "access_token": "ya29.a0AfH6SMC..."
}
```

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/extract-and-append" \
  -H "Content-Type: application/json" \
  -d '{
    "spreadsheet_id": "YOUR_SPREADSHEET_ID",
    "sheet_name": "Sheet1",
    "limit": 10,
    "access_token": "YOUR_ACCESS_TOKEN"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully extracted 10 rows and appended to Google Sheets",
  "extracted_data": [...],
  "sheets_result": {...},
  "performance": {
    "extraction_time": 2.345,
    "append_time": 1.234,
    "total_time": 3.579
  }
}
```

### 5. Get Google Sheets API Request Details

**GET** `/api/sheets/request-details`

Returns detailed API request information for Postman testing.

**Query Parameters:**
- `spreadsheet_id` (optional): Example spreadsheet ID
- `sheet_name` (optional): Example sheet name

**Response:**
```json
{
  "method": "POST",
  "url": "https://sheets.googleapis.com/v4/spreadsheets/SPREADSHEET_ID/values/SHEET_NAME:append",
  "headers": {
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_ACCESS_TOKEN_HERE"
  },
  "query_parameters": {
    "valueInputOption": "RAW",
    "insertDataOption": "INSERT_ROWS"
  },
  "body": {
    "values": [
      ["2022", "Argentina", "4–2", "France"],
      ["2018", "France", "4–2", "Croatia"]
    ],
    "majorDimension": "ROWS"
  },
  "authentication": {
    "type": "OAuth2",
    "scopes": [
      "https://www.googleapis.com/auth/spreadsheets",
      "https://www.googleapis.com/auth/drive"
    ]
  },
  "example_curl": "curl -X POST 'https://sheets.googleapis.com/v4/spreadsheets/...' ..."
}
```

### 6. Get Wikipedia CSS Selectors

**GET** `/api/wikipedia/selectors`

Returns CSS selectors for extracting data from Wikipedia table.

**Response:**
```json
{
  "table_selector": "table.wikitable",
  "row_selector": "table.wikitable tr",
  "year_column": "td:nth-child(1)",
  "winner_column": "td:nth-child(2)",
  "score_column": "td:nth-child(3)",
  "runners_up_column": "td:nth-child(4)",
  "description": "CSS selectors for extracting World Cup finals data from Wikipedia table"
}
```

### 7. Get OAuth Setup Instructions

**GET** `/api/oauth/setup`

Returns step-by-step OAuth2 setup instructions.

**Response:**
```json
{
  "steps": [
    "1. Go to Google Cloud Console (https://console.cloud.google.com/)",
    "2. Create a new project or select an existing one",
    "3. Enable the Google Sheets API and Google Drive API",
    "4. Create credentials (OAuth 2.0 Client ID)",
    "5. Add authorized redirect URIs",
    "6. Use the client ID and secret to obtain access tokens"
  ],
  "required_scopes": [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
  ],
  "oauth_flow_url": "https://accounts.google.com/o/oauth2/v2/auth",
  "token_url": "https://oauth2.googleapis.com/token"
}
```

### 8. Create New Spreadsheet

**POST** `/api/sheets/create`

Creates a new Google Spreadsheet.

**Request Body:**
```json
{
  "title": "FIFA World Cup Finals Data",
  "access_token": "ya29.a0AfH6SMC..."
}
```

### 9. Get Postman Collection

**GET** `/api/docs/postman`

Returns a complete Postman collection JSON for testing all endpoints.

### 10. Health Check

**GET** `/api/health`

Returns API health status.

**Response:**
```json
{
  "status": "healthy",
  "service": "FIFA World Cup Finals API"
}
```

## Data Models

### WorldCupFinal

```json
{
  "year": 2022,
  "winner": "Argentina",
  "score": "4–2",
  "runners_up": "France"
}
```

**Fields:**
- `year` (integer): Year of the World Cup (1930-2030)
- `winner` (string): Winning team name (max 50 chars)
- `score` (string): Final score in format "X–Y"
- `runners_up` (string): Runner-up team name (max 50 chars)

## Error Handling

### Error Response Format

```json
{
  "success": false,
  "error": "Error message",
  "details": {
    "field": "field_name",
    "additional_info": "..."
  },
  "timestamp": 1634567890.123
}
```

### HTTP Status Codes

- `200` - Success
- `400` - Bad Request (validation errors)
- `401` - Unauthorized (authentication errors)
- `429` - Too Many Requests (rate limiting)
- `500` - Internal Server Error

### Common Validation Errors

1. **Invalid Spreadsheet ID**
   ```json
   {
     "success": false,
     "error": "Validation error: Invalid spreadsheet ID format",
     "details": {"field": "spreadsheet_id"}
   }
   ```

2. **Invalid Extraction Limit**
   ```json
   {
     "success": false,
     "error": "Validation error: Limit cannot exceed 50",
     "details": {"field": "limit"}
   }
   ```

3. **Missing Required Fields**
   ```json
   {
     "success": false,
     "error": "Validation error: Sheet name is required",
     "details": {"field": "sheet_name"}
   }
   ```

## Rate Limiting

- Maximum 50 records per extraction request
- Reasonable request rate limits apply
- Use appropriate delays between requests

## Google Sheets API Integration

### Required Setup

1. **Google Cloud Console Setup:**
   - Create project
   - Enable APIs (Sheets + Drive)
   - Create OAuth2 credentials

2. **OAuth2 Flow:**
   ```
   GET https://accounts.google.com/o/oauth2/v2/auth?
     client_id=YOUR_CLIENT_ID&
     redirect_uri=YOUR_REDIRECT_URI&
     scope=https://www.googleapis.com/auth/spreadsheets&
     response_type=code&
     access_type=offline
   ```

3. **Token Exchange:**
   ```bash
   curl -X POST https://oauth2.googleapis.com/token \
     -d "client_id=YOUR_CLIENT_ID" \
     -d "client_secret=YOUR_CLIENT_SECRET" \
     -d "code=AUTHORIZATION_CODE" \
     -d "grant_type=authorization_code" \
     -d "redirect_uri=YOUR_REDIRECT_URI"
   ```

### Direct Google Sheets API Call

If you want to call Google Sheets API directly (without using this backend):

```bash
curl -X POST \
  'https://sheets.googleapis.com/v4/spreadsheets/SPREADSHEET_ID/values/Sheet1:append?valueInputOption=RAW&insertDataOption=INSERT_ROWS' \
  -H 'Authorization: Bearer ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "values": [
      ["2022", "Argentina", "4–2", "France"],
      ["2018", "France", "4–2", "Croatia"]
    ],
    "majorDimension": "ROWS"
  }'
```

## Testing

### Using the Test Script

```bash
python test_api.py
```

### Manual Testing with cURL

1. **Test Wikipedia extraction:**
   ```bash
   curl "http://localhost:8000/api/extract-wikipedia-data?limit=5"
   ```

2. **Test health endpoint:**
   ```bash
   curl "http://localhost:8000/api/health"
   ```

3. **Get API request details:**
   ```bash
   curl "http://localhost:8000/api/sheets/request-details"
   ```

### Using Postman

1. Get the collection: `GET /api/docs/postman`
2. Import the JSON into Postman
3. Set environment variables:
   - `base_url`: `http://localhost:8000`
   - `access_token`: Your Google OAuth2 token
   - `spreadsheet_id`: Your Google Sheets ID

## Deployment

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python start.py
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build and run manually
docker build -t fifa-api .
docker run -p 8000:8000 fifa-api
```

### Production Deployment

1. Set environment variables:
   ```bash
   export HOST=0.0.0.0
   export PORT=8000
   export DEBUG=false
   export LOG_LEVEL=INFO
   ```

2. Use a production WSGI server:
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

## Troubleshooting

### Common Issues

1. **Wikipedia extraction fails:**
   - Check internet connection
   - Verify Wikipedia page structure hasn't changed
   - Check logs for detailed error messages

2. **Google Sheets API errors:**
   - Verify access token is valid and not expired
   - Check spreadsheet ID format
   - Ensure proper OAuth2 scopes are granted
   - Verify spreadsheet exists and is accessible

3. **Import errors:**
   - Ensure all dependencies are installed
   - Check Python version (3.8+ required)
   - Verify file structure is correct

### Debug Mode

Run with debug logging:
```bash
export LOG_LEVEL=DEBUG
python start.py
```

### Health Checks

Monitor API health:
```bash
curl http://localhost:8000/api/health
```

## Performance

- Wikipedia extraction: ~2-3 seconds for 10 records
- Google Sheets append: ~1-2 seconds per request
- Combined operation: ~3-5 seconds total
- Memory usage: ~50-100MB
- CPU usage: Low (I/O bound operations)

## Security Considerations

- OAuth2 tokens should be kept secure
- Use HTTPS in production
- Implement rate limiting for production use
- Validate all inputs
- Log security events
- Use environment variables for sensitive data

## Support

For issues and questions:
1. Check the logs for detailed error messages
2. Verify all prerequisites are met
3. Test individual endpoints to isolate issues
4. Use the health check endpoint to verify service status
