import os
import json
import frappe
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def get_google_drive_service():
    settings = frappe.get_doc("Google Drive Backup Settings")
    if not settings.enabled:
        frappe.throw("Google Drive Backup is not enabled in settings.")
    
    if not settings.service_account_json:
        frappe.throw("Service Account JSON is missing in Google Drive Backup Settings.")
    
    try:
        service_account_info = json.loads(settings.service_account_json)
        credentials = service_account.Credentials.from_service_account_info(
            service_account_info,
            scopes=["https://www.googleapis.com/auth/drive.file"]
        )
        service = build("drive", "v3", credentials=credentials)
        return service
    except Exception as e:
        frappe.log_error(message=str(e), title="Google Drive Authentication Error")
        frappe.throw(f"Failed to authenticate with Google Drive: {str(e)}")

def upload_to_gdrive(file_path, folder_id):
    if not os.path.exists(file_path):
        return None
    
    service = get_google_drive_service()
    if not service:
        return None
    
    file_name = os.path.basename(file_path)
    file_metadata = {
        "name": file_name,
        "parents": [folder_id] if folder_id else []
    }
    
    media = MediaFileUpload(file_path, resumable=True)
    
    try:
        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id"
        ).execute()
        return file.get("id")
    except Exception as e:
        frappe.log_error(message=str(e), title=f"Google Drive Upload Error: {file_name}")
        return None
