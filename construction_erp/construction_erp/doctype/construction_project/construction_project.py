# Copyright (c) 2026, Shahid Pervez and contributors
# For license information, please see license.txt

# import frappe
import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate


class ConstructionProject(Document):
    def validate(self):
        self.validate_dates()
        self.validate_budget_lines()
        self.calculate_total_budget()

    def validate_dates(self):
        if self.expected_end_date and self.start_date:
            if getdate(self.expected_end_date) < getdate(self.start_date):
                frappe.throw(_("Expected End Date cannot be before Start Date."))

    def validate_budget_lines(self):
        for row in self.budget_lines:
            if flt(row.budget_amount) <= 0:
                frappe.throw(
                    _("Row {0}: Budget Amount must be greater than zero.").format(row.idx)
                )

    def calculate_total_budget(self):
        self.approved_budget = sum(flt(row.budget_amount) for row in self.budget_lines)
