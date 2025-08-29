# Copyright (c) 2025, Ubaid Ali Khanzada and contributors
# For license information, please see license.txt


import frappe

def execute(filters=None):
    filters = filters or {}

    parent_dt = "Student"
    parentfield = "custom_ita_program"  # your Table MultiSelect fieldname

    # Find the child doctype behind the Table MultiSelect
    child_dt = frappe.get_meta(parent_dt).get_field(parentfield).options

    # Find the link field in the child row that points to Program
    child_meta = frappe.get_meta(child_dt)
    program_link_field = next(
        (df.fieldname for df in child_meta.fields
         if df.fieldtype == "Link" and df.options == "ITA Program"),
        None
    )
    if not program_link_field:
        frappe.throw(f"No Link field to Program in child doctype {child_dt}")

    conditions = [
        "sp.parenttype=%s",
        "sp.parentfield=%s",
        f"sp.`{program_link_field}` IS NOT NULL"
    ]
    params = [parent_dt, parentfield]

    # Optional filter example: only Active students
    if filters.get("student_status"):
        conditions.append("s.status=%s")
        params.append(filters["student_status"])

    sql = f"""
        SELECT sp.`{program_link_field}` AS program,
               COUNT(DISTINCT sp.parent) AS students
        FROM `tab{child_dt}` sp
        JOIN `tab{parent_dt}` s ON s.name = sp.parent
        WHERE {" AND ".join(conditions)}
        GROUP BY sp.`{program_link_field}`
        ORDER BY students DESC
    """
    rows = frappe.db.sql(sql, params)

    columns = [
        {"label": "ITA Program", "fieldname": "program", "fieldtype": "Link", "options": "Program", "width": 220},
        {"label": "Students", "fieldname": "students", "fieldtype": "Int", "width": 120},
    ]
    data = [{"program": r[0], "students": r[1]} for r in rows]
    return columns, data
