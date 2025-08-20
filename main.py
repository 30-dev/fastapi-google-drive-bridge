import os
import io
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from google.oauth2 import service_account
from googleapiclient.discovery import build, Resource
from googleapiclient.errors import HttpError

# --- Configuration ---
# Leer las credenciales de una variable de entorno para mayor seguridad en producción
# El contenido de credentials.json se guardará en la variable de entorno GOOGLE_CREDENTIALS_JSON
import json

SERVICE_ACCOUNT_INFO = json.loads(os.environ.get('GOOGLE_CREDENTIALS_JSON'))
SCOPES = [
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/spreadsheets.readonly'
]

# --- Google API Services Initialization ---
def get_google_api_services():
    try:
        creds = service_account.Credentials.from_service_account_info(
            SERVICE_ACCOUNT_INFO, scopes=SCOPES)
        drive_service = build('drive', 'v3', credentials=creds)
        sheets_service = build('sheets', 'v4', credentials=creds)
        return drive_service, sheets_service
    except Exception as e:
        print(f"An error occurred during API service initialization: {e}")
        return None, None

# --- FastAPI Application ---
app = FastAPI(
    title="FastAPI Google Drive/Sheets Bridge",
    description="An API to interact with Google Drive and Sheets using a service account.",
)

drive_service: Resource | None
sheets_service: Resource | None

@app.on_event("startup")
async def startup_event():
    global drive_service, sheets_service
    drive_service, sheets_service = get_google_api_services()
    if drive_service is None or sheets_service is None:
        print("Could not connect to Google services. API endpoints may not be available.")

@app.get("/", tags=["Root"])
def read_root():
    return {"status": "ok"}

# --- Google Drive Endpoints ---

@app.get("/drive/search", tags=["Google Drive"])
def search_file_by_name(name: str):
    """
    Searches for files by name. Returns a list of all matches,
    as multiple files can have the same name.
    """
    if drive_service is None:
        raise HTTPException(status_code=503, detail="Google Drive service is not available.")
    try:
        # Using a query `q` to filter by name
        # Note: This is a simple exact match. More complex queries are possible.
        query = f"name = '{name}'"
        results = drive_service.files().list(
            q=query,
            pageSize=10, 
            fields="nextPageToken, files(id, name, mimeType)").execute()
        items = results.get('files', [])
        return {"files": items}
    except HttpError as error:
        raise HTTPException(status_code=500, detail=str(error))

@app.get("/drive/files", tags=["Google Drive"])
def list_files_in_drive():
    """Lists top-level files accessible by the service account."""
    if drive_service is None:
        raise HTTPException(status_code=503, detail="Google Drive service is not available.")
    try:
        results = drive_service.files().list(
            pageSize=20, fields="nextPageToken, files(id, name, mimeType)").execute()
        return {"files": results.get('files', [])}
    except HttpError as error:
        raise HTTPException(status_code=500, detail=str(error))

@app.get("/files/{file_id}/download", tags=["Google Drive"])
def download_file(file_id: str):
    """Downloads a file (like a PDF or PNG) from Google Drive using its ID."""
    if drive_service is None:
        raise HTTPException(status_code=503, detail="Google Drive service is not available.")
    try:
        request = drive_service.files().get_media(fileId=file_id)
        downloader = io.BytesIO(request.execute())
        return StreamingResponse(downloader, media_type='application/octet-stream')
    except HttpError as error:
        raise HTTPException(status_code=500, detail=str(error))

# --- Google Sheets Endpoints ---

@app.get("/spreadsheets/{spreadsheet_id}/data", tags=["Google Sheets"])
def get_spreadsheet_data(spreadsheet_id: str, sheet_range: str = "Sheet1!A1:D10"):
    """
    Reads data from a Google Spreadsheet. `sheet_range` is e.g. 'Sheet1!A1:C5'.
    If only a sheet name is provided (e.g., 'Sheet1'), it will attempt to read the entire sheet.
    """
    if sheets_service is None:
        raise HTTPException(status_code=503, detail="Google Sheets service is not available.")
    try:
        sheet = sheets_service.spreadsheets()
        result = sheet.values().get(spreadsheetId=spreadsheet_id, range=sheet_range).execute()
        return {"values": result.get('values', [])}
    except HttpError as error:
        raise HTTPException(status_code=500, detail=str(error))

@app.get("/spreadsheets/{spreadsheet_id}/all-data", tags=["Google Sheets"])
def get_all_spreadsheet_data(spreadsheet_id: str):
    """
    Reads all data from all sheets within a Google Spreadsheet.
    Returns a dictionary where keys are sheet names and values are their data.
    """
    if sheets_service is None:
        raise HTTPException(status_code=503, detail="Google Sheets service is not available.")
    
    all_sheets_data = {}
    try:
        # First, get metadata to find all sheet names
        spreadsheet_metadata = sheets_service.spreadsheets().get(
            spreadsheetId=spreadsheet_id, fields='sheets.properties.title').execute()
        
        sheet_names = [sheet['properties']['title'] for sheet in spreadsheet_metadata.get('sheets', [])]
        
        # Then, get data for each sheet
        for sheet_name in sheet_names:
            result = sheets_service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id, range=sheet_name).execute()
            all_sheets_data[sheet_name] = result.get('values', [])
            
        return all_sheets_data
        
    except HttpError as error:
        raise HTTPException(status_code=500, detail=str(error))

if __name__ == "__main__":
    import uvicorn
    # This is for development purposes only.
    # For production, use a proper ASGI server like Gunicorn or Uvicorn with multiple workers.
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
