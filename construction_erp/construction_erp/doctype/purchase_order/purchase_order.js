// Copyright (c) 2026, Your Name and contributors
// For license information, please see license.txt

frappe.ui.form.on("Purchase Order", {
	setup(frm) {
		// Hide disabled vendors
		frm.set_query("vendor", () => {
			return { filters: { disabled: 0 } };
		});

		// Hide completed and cancelled projects
		frm.set_query("project", () => {
			return { filters: { status: ["not in", ["Completed", "Cancelled"]] } };
		});
	},

	items_remove(frm) {
		// A row was deleted from the Items grid
		calculate_totals(frm);
	},
});

frappe.ui.form.on("Purchase Order Item", {
	material(frm, cdt, cdn) {
		// Runs when a Material is picked in a row.
		// cdt = child doctype name, cdn = the row's unique name
		const row = locals[cdt][cdn];

		if (!row.material) {
			return;
		}

		frappe.db.get_value("Material", row.material, "standard_rate").then((r) => {
			frappe.model.set_value(cdt, cdn, "rate", flt(r.message.standard_rate));
		});
	},

	quantity(frm, cdt, cdn) {
		calculate_row(frm, cdt, cdn);
	},

	rate(frm, cdt, cdn) {
		calculate_row(frm, cdt, cdn);
	},
});

function calculate_row(frm, cdt, cdn) {
	const row = locals[cdt][cdn];
	frappe.model.set_value(cdt, cdn, "amount", flt(row.quantity) * flt(row.rate));
	calculate_totals(frm);
}

function calculate_totals(frm) {
	let total = 0;
	(frm.doc.items || []).forEach((row) => {
		total += flt(row.quantity) * flt(row.rate);
	});
	frm.set_value("total_amount", total);
}