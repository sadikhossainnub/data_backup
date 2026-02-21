import frappe
from frappe.utils.backups import new_backup
from data_backup.utils import upload_to_gdrive
import os

def take_backup_and_upload():
    settings = frappe.get_doc("Google Drive Backup Settings")
    if not settings.enabled:
        return

    # Trigger Frappe's backup system
    # older_than is irrelevant here since we want a fresh one
    # force=True ensures a new backup is created
    backup = new_backup(
        ignore_files=not (settings.backup_public_files or settings.backup_private_files),
        backup_path_db=None,
        backup_path_files=None,
        backup_path_private_files=None,
        force=True
    )

    files_to_upload = []
    if settings.backup_database:
        files_to_upload.append(backup.backup_path_db)
    
    if settings.backup_public_files:
        files_to_upload.append(backup.backup_path_files)
        
    if settings.backup_private_files:
        files_to_upload.append(backup.backup_path_private_files)

    success_count = 0
    total_files = len(files_to_upload)
    
    frappe.publish_realtime("data_backup_progress", {"status": "Uploading files...", "progress": 50})

    for i, file_path in enumerate(files_to_upload):
        if file_path and os.path.exists(file_path):
            file_name = os.path.basename(file_path)
            frappe.publish_realtime("data_backup_progress", {"status": f"Uploading {file_name}...", "progress": 50 + int((i/total_files)*40)})
            
            file_id = upload_to_gdrive(file_path, settings.folder_id)
            if file_id:
                success_count += 1
            else:
                error_msg = f"Failed to upload {file_name}. Check if the Service Account has 'Editor' access to the folder."
                frappe.log_error(error_msg, "Backup Upload Failure")
                frappe.publish_realtime("data_backup_progress", {"status": error_msg, "error": True})

    if success_count > 0:
        settings.last_backup_on = frappe.utils.now_datetime()
        settings.db_update()
        frappe.db.commit()
        frappe.publish_realtime("data_backup_progress", {"status": "Backup completed successfully!", "progress": 100})
    else:
        frappe.publish_realtime("data_backup_progress", {"status": "Backup failed. See Error Log for details.", "error": True})
