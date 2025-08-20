# Gemini Context: fastapi-google-drive-bridge

This project is a FastAPI application that acts as a bridge to Google Drive.

## Technology Stack

*   **Backend:** Python with FastAPI
*   **Google Services:** Google Drive API

## Project Structure

*   `main.py`: The main FastAPI application file.
*   `requirements.txt`: Contains the Python dependencies.
*   `credentials.json`: Stores Google API credentials. **This file is sensitive and should not be committed to version control.**
*   `README.md`: Project documentation.

## How to Run

1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Run the FastAPI server:**
    ```bash
    uvicorn main:app --reload
    ```

## My Role

My primary goal is to assist in developing, debugging, and documenting this application. I will adhere to the existing code style and conventions. I should be aware of the interaction between the FastAPI backend and the Google Drive API, paying close attention to how `credentials.json` is used for authentication.
