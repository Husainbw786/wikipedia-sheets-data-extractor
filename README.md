# FIFA World Cup Finals Data Extraction API

A Python FastAPI backend that extracts FIFA World Cup finals data from Wikipedia and appends it to Google Sheets using the Google Sheets API.

## Features

- **Wikipedia Data Extraction**: Extracts the first 10 rows from the "List of FIFA World Cup finals" Wikipedia table
- **Google Sheets Integration**: Appends extracted data to Google Sheets via API
- **RESTful API**: Clean, well-documented REST endpoints
- **Data Validation**: Pydantic models for data validation and serialization
- **Error Handling**: Comprehensive error handling and logging
- **Postman Collection**: Auto-generated Postman collection for testing

## Project Structure

```
├── main.py                     # FastAPI application entry point
├── models/
│   ├── __init__.py
│   └── world_cup_data.py      # Pydantic models for data validation
├── services/
│   ├── __init__.py
│   ├── wikipedia_extractor.py  # Wikipedia data extraction service
│   └── google_sheets_service.py # Google Sheets API integration
├── requirements.txt            # Python dependencies
└── README.md                  # This file
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd fifa-world-cup-api
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

1. **Start the FastAPI server**:
   ```bash
   python main.py
   ```
   Or using uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Access the API**:
   - API Base URL: `http://localhost:8000`
   - Interactive API Docs: `http://localhost:8000/docs`
   - ReDoc Documentation: `http://localhost:8000/redoc`

## API Endpoints

### Core Endpoints

#### 1. Extract Wikipedia Data
```http
GET /api/extract-wikipedia-data?limit=10
```
Extracts FIFA World Cup finals data from Wikipedia.

**Parameters**:
- `limit` (optional): Number of rows to extract (default: 10, max: 50)

**Response**:
```json
{
  "success": true,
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
```

#### 2. Append to Google Sheets
```http
POST /api/append-to-sheets
```
Appends World Cup finals data to Google Sheets.

**Request Body**:
```json
{
  "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
  "sheet_name": "Sheet1",
  "access_token": "your_oauth_access_token",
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

#### 3. Extract and Append (Combined Operation)
```http
POST /api/extract-and-append
```
Extracts data from Wikipedia and appends to Google Sheets in one operation.

**Request Body**:
```json
{
  "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
  "sheet_name": "Sheet1",
  "limit": 10,
  "access_token": "your_oauth_access_token"
}
```

### Utility Endpoints

#### 4. Get Google Sheets API Request Details
```http
GET /api/sheets/request-details?spreadsheet_id=ID&sheet_name=Sheet1
```
Returns detailed API request information for Postman testing, including:
- Complete URL with parameters
- Required headers
- Request body format
- cURL command example

#### 5. Get Wikipedia CSS Selectors
```http
GET /api/wikipedia/selectors
```
Returns CSS selectors for extracting data from the Wikipedia table (useful for DOM path extraction).

#### 6. Get OAuth Setup Instructions
```http
GET /api/oauth/setup
```
Returns step-by-step instructions for setting up Google OAuth2 authentication.

#### 7. Create New Spreadsheet
```http
POST /api/sheets/create
```
Creates a new Google Spreadsheet.

#### 8. Get Postman Collection
```http
GET /api/docs/postman
```
Returns a complete Postman collection JSON for testing all endpoints.

## Google Sheets API Setup

### Prerequisites
1. Google Cloud Console account
2. Google Sheets API enabled
3. OAuth2 credentials configured

### Setup Steps

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create or select a project**
3. **Enable APIs**:
   - Google Sheets API
   - Google Drive API
4. **Create OAuth2 Credentials**:
   - Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
   - Set application type to "Web application"
   - Add authorized redirect URIs
5. **Get Access Token**:
   - Use OAuth2 flow to obtain access token
   - Include required scopes: `https://www.googleapis.com/auth/spreadsheets`

### Required Scopes
```
https://www.googleapis.com/auth/spreadsheets
https://www.googleapis.com/auth/drive
```

## Data Schema

### WorldCupFinal Model
```python
{
  "year": int,        # Year of the World Cup
  "winner": str,      # Winning team name
  "score": str,       # Final score (e.g., "4–2")
  "runners_up": str   # Runner-up team name
}
```

## Testing with Postman

1. **Get Postman Collection**:
   ```http
   GET http://localhost:8000/api/docs/postman
   ```

2. **Import the collection** into Postman

3. **Set environment variables**:
   - `base_url`: `http://localhost:8000`
   - `access_token`: Your Google OAuth2 access token
   - `spreadsheet_id`: Your Google Sheets ID

4. **Test endpoints** in the following order:
   - Extract Wikipedia Data
   - Append to Google Sheets
   - Extract and Append

## Example Usage

### 1. Extract Data from Wikipedia
```bash
curl -X GET "http://localhost:8000/api/extract-wikipedia-data?limit=5"
```

### 2. Append Data to Google Sheets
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

### 3. Complete Workflow (Extract + Append)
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

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Missing required parameters
- **500 Internal Server Error**: Wikipedia extraction failures, Google Sheets API errors
- **Detailed error messages** in response body

## Security Considerations

- **OAuth2 Authentication**: Uses Google OAuth2 for secure API access
- **Token Management**: Access tokens should be kept secure and refreshed regularly
- **CORS**: Configured for cross-origin requests
- **Input Validation**: All inputs validated using Pydantic models

## Development

### Running in Development Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Testing
The API includes built-in health checks and detailed logging for debugging.

### Adding New Features
1. Add new models in `models/`
2. Create services in `services/`
3. Add endpoints in `main.py`
4. Update documentation

## Troubleshooting

### Common Issues

1. **Wikipedia Extraction Fails**:
   - Check internet connection
   - Verify Wikipedia page structure hasn't changed
   - Check CSS selectors

2. **Google Sheets API Errors**:
   - Verify access token is valid and not expired
   - Check spreadsheet ID is correct
   - Ensure proper OAuth2 scopes are granted

3. **Import Errors**:
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility (3.8+)

### Logs and Debugging
- Check console output for detailed error messages
- Use `/api/health` endpoint to verify service status
- Test individual components using utility endpoints

## License

This project is created for educational purposes as part of an IE assignment.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request

## Support

For issues and questions, please check the API documentation at `/docs` or create an issue in the repository.
