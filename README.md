# FastAPI Google Drive Bridge

This project provides a FastAPI backend to interact with the Google Drive API. It's designed to be used as a tool for a GPT agent, allowing it to list, search, and read files from a connected Google Drive account.

## Setup Instructions

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Google Cloud Setup**:
    - Create a new project in the [Google Cloud Console](https://console.cloud.google.com/).
    - Enable the **Google Drive API** for your project.
    - Create a **Service Account**. Go to "Credentials", click "Create Credentials", and select "Service Account".
    - Download the JSON key file for the service account. Rename it to `credentials.json` and place it in the root of this project directory.
    - **Important**: The `credentials.json` file contains sensitive information. Ensure it is not committed to version control. The `.gitignore` file is already configured to ignore it.

3.  **Share Google Drive Folder**:
    - Open the `credentials.json` file and find the `client_email` address (e.g., `your-service-account@your-project.iam.gserviceaccount.com`).
    - In your Google Drive, create a new folder or choose an existing one that you want the agent to have access to.
    - Share this folder with the `client_email` address, giving it at least "Viewer" permissions.

4.  **Run the Application**:
    ```bash
    uvicorn main:app --reload
    ```

The API will be available at `http://127.0.0.1:8000`.
