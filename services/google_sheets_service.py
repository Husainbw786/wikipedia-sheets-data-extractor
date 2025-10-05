"""
Google Sheets integration service for appending World Cup finals data
"""
import aiohttp
import asyncio
from typing import List, Dict, Any, Optional
import json
from models.world_cup_data import WorldCupFinal


class GoogleSheetsService:
    """Service for integrating with Google Sheets API"""
    
    def __init__(self):
        self.base_url = "https://sheets.googleapis.com/v4/spreadsheets"
        self.scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
    
    async def append_data(
        self, 
        spreadsheet_id: str, 
        sheet_name: str, 
        data: List[WorldCupFinal],
        access_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Append World Cup finals data to Google Sheets
        
        Args:
            spreadsheet_id: Google Sheets spreadsheet ID
            sheet_name: Name of the sheet to append data to
            data: List of WorldCupFinal objects to append
            access_token: OAuth2 access token (if not provided, will use service account)
            
        Returns:
            Dict containing the API response
        """
        try:
            # Convert data to rows format
            rows = self._convert_data_to_rows(data)
            
            # Prepare the request
            url = f"{self.base_url}/{spreadsheet_id}/values/{sheet_name}:append"
            
            headers = {
                "Content-Type": "application/json"
            }
            
            # Add authorization header
            if access_token:
                headers["Authorization"] = f"Bearer {access_token}"
            else:
                # For demo purposes, we'll show the structure
                # In production, you'd use service account credentials
                headers["Authorization"] = "Bearer YOUR_ACCESS_TOKEN_HERE"
            
            payload = {
                "values": rows,
                "majorDimension": "ROWS"
            }
            
            params = {
                "valueInputOption": "RAW",
                "insertDataOption": "INSERT_ROWS"
            }
            
            # Make the API request
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url, 
                    headers=headers, 
                    json=payload, 
                    params=params
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        return {
                            "success": True,
                            "spreadsheet_id": spreadsheet_id,
                            "sheet_name": sheet_name,
                            "rows_added": len(rows),
                            "updated_range": result.get("updates", {}).get("updatedRange"),
                            "updated_rows": result.get("updates", {}).get("updatedRows"),
                            "updated_columns": result.get("updates", {}).get("updatedColumns"),
                            "updated_cells": result.get("updates", {}).get("updatedCells")
                        }
                    else:
                        error_text = await response.text()
                        raise Exception(f"Google Sheets API error: {response.status} - {error_text}")
                        
        except Exception as e:
            raise Exception(f"Failed to append data to Google Sheets: {str(e)}")
    
    def _convert_data_to_rows(self, data: List[WorldCupFinal]) -> List[List[str]]:
        """
        Convert WorldCupFinal objects to rows format for Google Sheets
        
        Args:
            data: List of WorldCupFinal objects
            
        Returns:
            List of rows, where each row is a list of cell values
        """
        rows = []
        
        # Add header row if this is the first append (you might want to check this)
        # rows.append(["Year", "Winner", "Score", "Runners-up"])
        
        # Convert each WorldCupFinal to a row
        for final in data:
            row = [
                str(final.year),
                final.winner,
                final.score,
                final.runners_up
            ]
            rows.append(row)
        
        return rows
    
    def get_api_request_details(
        self, 
        spreadsheet_id: str, 
        sheet_name: str, 
        data: List[WorldCupFinal]
    ) -> Dict[str, Any]:
        """
        Get detailed API request information for Postman testing
        
        Args:
            spreadsheet_id: Google Sheets spreadsheet ID
            sheet_name: Name of the sheet
            data: Sample data
            
        Returns:
            Dict containing complete API request details
        """
        rows = self._convert_data_to_rows(data)
        
        return {
            "method": "POST",
            "url": f"{self.base_url}/{spreadsheet_id}/values/{sheet_name}:append",
            "headers": {
                "Content-Type": "application/json",
                "Authorization": "Bearer YOUR_ACCESS_TOKEN_HERE"
            },
            "query_parameters": {
                "valueInputOption": "RAW",
                "insertDataOption": "INSERT_ROWS"
            },
            "body": {
                "values": rows,
                "majorDimension": "ROWS"
            },
            "authentication": {
                "type": "OAuth2",
                "scopes": self.scopes,
                "note": "You need to obtain an access token using Google OAuth2 flow"
            },
            "example_curl": self._generate_curl_example(spreadsheet_id, sheet_name, rows)
        }
    
    def _generate_curl_example(
        self, 
        spreadsheet_id: str, 
        sheet_name: str, 
        rows: List[List[str]]
    ) -> str:
        """Generate a curl command example"""
        url = f"{self.base_url}/{spreadsheet_id}/values/{sheet_name}:append"
        body = json.dumps({
            "values": rows,
            "majorDimension": "ROWS"
        })
        
        curl_command = f"""curl -X POST '{url}?valueInputOption=RAW&insertDataOption=INSERT_ROWS' \\
  -H 'Content-Type: application/json' \\
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN_HERE' \\
  -d '{body}'"""
        
        return curl_command
    
    async def create_spreadsheet(
        self, 
        title: str, 
        access_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new Google Spreadsheet
        
        Args:
            title: Title for the new spreadsheet
            access_token: OAuth2 access token
            
        Returns:
            Dict containing spreadsheet creation details
        """
        try:
            url = self.base_url
            
            headers = {
                "Content-Type": "application/json"
            }
            
            if access_token:
                headers["Authorization"] = f"Bearer {access_token}"
            else:
                headers["Authorization"] = "Bearer YOUR_ACCESS_TOKEN_HERE"
            
            payload = {
                "properties": {
                    "title": title
                },
                "sheets": [
                    {
                        "properties": {
                            "title": "FIFA World Cup Finals",
                            "gridProperties": {
                                "rowCount": 1000,
                                "columnCount": 10
                            }
                        }
                    }
                ]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        return {
                            "success": True,
                            "spreadsheet_id": result.get("spreadsheetId"),
                            "spreadsheet_url": result.get("spreadsheetUrl"),
                            "title": result.get("properties", {}).get("title")
                        }
                    else:
                        error_text = await response.text()
                        raise Exception(f"Failed to create spreadsheet: {response.status} - {error_text}")
                        
        except Exception as e:
            raise Exception(f"Failed to create Google Spreadsheet: {str(e)}")
    
    def get_oauth_setup_instructions(self) -> Dict[str, Any]:
        """
        Get instructions for setting up Google OAuth2 authentication
        
        Returns:
            Dict containing setup instructions
        """
        return {
            "steps": [
                "1. Go to Google Cloud Console (https://console.cloud.google.com/)",
                "2. Create a new project or select an existing one",
                "3. Enable the Google Sheets API and Google Drive API",
                "4. Create credentials (OAuth 2.0 Client ID)",
                "5. Add authorized redirect URIs",
                "6. Use the client ID and secret to obtain access tokens"
            ],
            "required_scopes": self.scopes,
            "oauth_flow_url": "https://accounts.google.com/o/oauth2/v2/auth",
            "token_url": "https://oauth2.googleapis.com/token",
            "example_auth_url": "https://accounts.google.com/o/oauth2/v2/auth?client_id=YOUR_CLIENT_ID&redirect_uri=YOUR_REDIRECT_URI&scope=https://www.googleapis.com/auth/spreadsheets&response_type=code&access_type=offline"
        }
