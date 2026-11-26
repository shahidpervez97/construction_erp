# Copyright (c) 2026, Shahid Pervez and contributors
# For license information, please see license.txt

import re

import frappe
from frappe import _
from frappe.model.document import Document

PAYMENT_TERM_DAYS = {
    "Advance": 0,
    "Net 15": 15,
    "Net 30": 30,
    "Net 45": 45,
    "Net 60": 60,
}

GSTIN_PATTERN = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")


class Vendor(Document):
    def validate(self):
        self.clean_fields()
        self.validate_gstin()
        self.set_credit_days()
        self.validate_primary_contact()

    def clean_fields(self):
        if self.vendor_name:
            self.vendor_name = self.vendor_name.strip()
        if self.gstin:
            self.gstin = self.gstin.strip().upper()
        if self.pan:
            self.pan = self.pan.strip().upper()

    def validate_gstin(self):
        if self.gstin and not GSTIN_PATTERN.match(self.gstin):
            frappe.throw(_("GSTIN {0} is not in a valid format.").format(self.gstin))

    def set_credit_days(self):
        self.credit_days = PAYMENT_TERM_DAYS.get(self.payment_terms, 0)

    def validate_primary_contact(self):
        if not self.contacts:
            return

        primary_rows = [row for row in self.contacts if row.is_primary]

        if len(primary_rows) > 1:
            frappe.throw(_("Only one contact can be marked as Primary."))

        if not primary_rows:
            # Default: the first contact becomes primary
            self.contacts[0].is_primary = 1
