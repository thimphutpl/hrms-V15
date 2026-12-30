// Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Employee Attendance Report"] = {
	
	"filters": [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			reqd: 1,
			default: frappe.datetime.month_start()
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			fieldtype: "Date",
			reqd: 1,
			default: frappe.datetime.month_end()
		},
		 {
        fieldname: "show_shift",
        label: __("Show Shift"),
        fieldtype: "Check",
        default: 0
    }
	],

	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		const summarized_view = frappe.query_report.get_filter_value("summarized_view");
		const group_by = frappe.query_report.get_filter_value("group_by");

		if (group_by && column.colIndex === 1) {
			value = "<strong>" + value + "</strong>";
		}

		if (!summarized_view) {
			if ((group_by && column.colIndex > 3) || (!group_by && column.colIndex > 2)) {
				if (value == "P")
					value = "<span style='color:green;font-weight:bold'>" + value + "</span>";
				else if (value == "A") value = "<span style='color:red;font-weight:bold'>" + value + "</span>";
				else if (value == "HD") value = "<span style='color:orange;font-weight:bold'>" + value + "</span>";
				else if (value == "L") value = "<span style='color:#318AD8;font-weight:bold'>" + value + "</span>";
				else if (value == "T") value = "<span style='color:blue;font-weight:bold'>" + value + "</span>";
			}
		}

		return value;
	},
};
