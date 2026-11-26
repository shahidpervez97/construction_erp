# Copyright (c) 2026, Shahid Pervez and contributors
# For license information, please see license.txt

# import frappe
import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class Material(Document):
    def validate(self):
        self.clean_names()
        self.validate_rate()

    def clean_names(self):
        # Remove accidental leading/trailing spaces
        if self.material_name:
            self.material_name = self.material_name.strip()

    def validate_rate(self):
        if flt(self.standard_rate) < 0:
            frappe.throw(_("Standard Rate cannot be negative."))