# apps/ita_lms/ita_lms/api/instructor.py
import frappe

@frappe.whitelist()  # login required by default
def get_instructor_school_for_me():
    """Return custom_school from Instructor where custom_user_id matches the logged-in user."""
    user = frappe.session.user
    user_doc = frappe.get_doc("User", user)
    email = (user_doc.email or "").strip()
    uname  = (user_doc.name or "").strip()

    # build robust match set
    candidates = [c for c in {email, uname, email.lower(), uname.lower()} if c]
    if not candidates:
        return {"found": False, "custom_school": ""}

    rows = frappe.get_all(
        "Instructor",
        filters={"custom_user_id": ["in", candidates]},
        fields=["name", "custom_school"],
        limit=1,
        # Tip: set to False after you grant proper Read perms on Instructor
        ignore_permissions=True
    )

    if not rows:
        return {"found": False, "custom_school": ""}

    return {"found": True, "custom_school": rows[0].get("custom_school") or ""}
