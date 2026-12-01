# Copyright (c) 2026, Shahid Pervez and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate

CLOSED_PROJECT_STATUSES = ("Completed", "Cancelled")


class PurchaseOrder(Document):
    def validate(self):
        self.validate_dates()
        self.validate_vendor()
        self.validate_project()
        self.validate_items()
        self.calculate_totals()
        self.set_status()

    def before_cancel(self):
        self.status = "Cancelled"

    def validate_dates(self):
        if self.expected_delivery_date and self.order_date:
            if getdate(self.expected_delivery_date) < getdate(self.order_date):
                frappe.throw(_("Expected Delivery Date cannot be before Order Date."))

    def validate_vendor(self):
        if frappe.db.get_value("Vendor", self.vendor, "disabled"):
            frappe.throw(_("Vendor {0} is disabled.").format(self.vendor))

    def validate_project(self):
        project_status = frappe.db.get_value("Construction Project", self.project, "status")
        if project_status in CLOSED_PROJECT_STATUSES:
            frappe.throw(
                _("Cannot raise a Purchase Order against a {0} project.").format(project_status)
            )

    def validate_items(self):
        if not self.items:
            frappe.throw(_("Please add at least one item."))

        for row in self.items:
            if flt(row.quantity) <= 0:
                frappe.throw(_("Row {0}: Quantity must be greater than zero.").format(row.idx))
            if flt(row.rate) < 0:
                frappe.throw(_("Row {0}: Rate cannot be negative.").format(row.idx))

    def calculate_totals(self):
        total = 0
        for row in self.items:
            row.amount = flt(row.quantity) * flt(row.rate)
            total += row.amount
        self.total_amount = total

    def set_status(self):
        if self.docstatus == 0 and not self.status:
            self.status = "Draft"
        elif self.docstatus == 1:
            self.status = "Approved"