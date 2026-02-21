import frappe
from frappe.model.document import Document

class GoogleDriveBackupSettings(Document):
    @frappe.whitelist()
    def backup_now(self):
        from data_backup.tasks import take_backup_and_upload
        take_backup_and_upload()
        return True
