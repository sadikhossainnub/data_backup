frappe.ui.form.on("Google Drive Backup Settings", {
    onload: function (frm) {
        frappe.realtime.on("data_backup_progress", (data) => {
            if (data.status) {
                frappe.show_alert({
                    message: __(data.status),
                    indicator: data.error ? "red" : "blue"
                });
            }
            if (data.progress === 100) {
                frm.reload_doc();
            }
        });
    },
    backup_now: function (frm) {
        frappe.msgprint(__("Starting backup..."));
        frm.call({
            method: "backup_now",
            doc: frm.doc,
            callback: function (r) {
                if (!r.exc) {
                    // Initial confirmation message
                }
            }
        });
    }
});
