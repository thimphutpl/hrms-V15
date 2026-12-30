
import calendar
from datetime import timedelta

import frappe
from frappe import _
from frappe.utils import getdate, today,cint


def execute(filters=None):
	if not filters or not filters.get("from_date") or not filters.get("to_date"):
		return [], []

	from_date = getdate(filters.from_date)
	to_date = getdate(filters.to_date)

	if from_date > to_date:
		frappe.throw(_("From Date cannot be greater than To Date."))

	columns = get_columns(from_date, to_date)
	data = get_data(from_date, to_date,filters)

	return columns, data


def get_columns(from_date, to_date):
	columns = [
		{
			"label": _("Employee"),
			"fieldname": "employee",
			"fieldtype": "Link",
			"options": "Employee",
			"width": 140,
		},
		{
			"label": _("Employee Name"),
			"fieldname": "employee_name",
			"fieldtype": "Data",
			"width": 180,
		},
		{
			"label": _("Attendance Branch"),
			"fieldname": "attendance_branch",
			"fieldtype": "Link",
			"options": "Branch",
			"width": 180,
		},
	]

	current = from_date

	while current <= to_date:
		columns.append({
			"label": f"{current.day} {calendar.day_abbr[current.weekday()]}",
			"fieldname": current.strftime("%Y_%m_%d"),
			"fieldtype": "Data",
			"width": 80,
		})

		current += timedelta(days=1)

	return columns


# def get_data(from_date, to_date,filters):

# 	today_date = getdate(today())
# 	show_shift = cint(filters.get("show_shift"))

# 	employees = frappe.get_all(
# 		"Employee",
# 		filters={
# 			"status": "Active",
# 			"attendance_branch": ["is", "set"]
# 		},
# 		fields=[
# 			"name",
# 			"employee_name",
# 			"holiday_list",
# 			"attendance_branch"
# 		],
# 		order_by="name"
# 	)

# 	data = []

# 	attendance_records = frappe.get_all(
# 		"Attendance",
# 		filters={
# 			"attendance_date": ["between", [from_date, to_date]],
# 			"docstatus": 1
# 		},
# 		fields=[
# 			"employee",
# 			"attendance_date",
# 			"status",
# 			"shift"
# 		]
# 	)

# 	# Create attendance lookup
# 	attendance_map = {}

# 	for att in attendance_records:
# 		key = (
# 			att.employee,
# 			getdate(att.attendance_date).strftime("%Y_%m_%d")
# 		)

# 		attendance_map[key] = att

# 	# Generate employee-wise attendance
# 	for employee in employees:

# 		row = {
# 			"employee": employee.name,
# 			"employee_name": employee.employee_name,
# 			"attendance_branch": employee.attendance_branch
# 		}

# 		current = from_date

# 		while current <= to_date:

# 			date_key = current.strftime("%Y_%m_%d")
# 			key = (employee.name, date_key)

# 			if key in attendance_map:

# 				att = attendance_map[key]

# 				if att.status == "Present":
# 					if show_shift:
# 						value = att.shift
# 					else:
# 						value = "P"

# 				elif att.status == "On Leave":
# 					value = "L"

# 				elif att.status == "Half Day":
# 					value = "HD"

# 				elif att.status == "Tour":
# 					value = "T"

# 				elif att.status == "Absent":
# 					value = "A"

# 				else:
# 					value = ""

# 				row[date_key] = value

# 			elif current < today_date:
# 				row[date_key] = "A"

# 			else:
# 				row[date_key] = ""

# 			current += timedelta(days=1)

# 		data.append(row)

# 	return data
def get_data(from_date, to_date, filters):

    today_date = getdate(today())
    show_shift = cint(filters.get("show_shift"))

    employees = frappe.get_all(
        "Employee",
        filters={
            "status": "Active",
            "attendance_branch": ["is", "set"]
        },
        fields=[
            "name",
            "employee_name",
            "holiday_list",
            "attendance_branch"
        ],
        order_by="name"
    )

    data = []

    attendance_records = frappe.get_all(
        "Attendance",
        filters={
            "attendance_date": ["between", [from_date, to_date]],
            "docstatus": 1
        },
        fields=[
            "employee",
            "attendance_date",
            "status",
            "shift"
        ]
    )

    attendance_map = {}

    for att in attendance_records:
        key = (
            att.employee,
            getdate(att.attendance_date).strftime("%Y_%m_%d")
        )
        attendance_map[key] = att

    # Get holidays for all employees' Holiday Lists
    holiday_lists = list(set(
        emp.holiday_list for emp in employees if emp.holiday_list
    ))

    holiday_map = {}

    if holiday_lists:
        holidays = frappe.get_all(
            "Holiday",
            filters={
                "parent": ["in", holiday_lists],
                "holiday_date": ["between", [from_date, to_date]]
            },
            fields=[
                "parent",
                "holiday_date"
            ]
        )

        for holiday in holidays:
            key = (
                holiday.parent,
                getdate(holiday.holiday_date).strftime("%Y_%m_%d")
            )
            holiday_map[key] = True

    # Generate employee-wise attendance
    for employee in employees:

        row = {
            "employee": employee.name,
            "employee_name": employee.employee_name,
            "attendance_branch": employee.attendance_branch
        }

        current = from_date

        while current <= to_date:

            date_key = current.strftime("%Y_%m_%d")
            key = (employee.name, date_key)

            if key in attendance_map:

                att = attendance_map[key]

                if att.status == "Present":
                    value = att.shift if show_shift else "P"

                elif att.status == "On Leave":
                    value = "L"

                elif att.status == "Half Day":
                    value = "HD"

                elif att.status == "Tour":
                    value = "T"

                elif att.status == "Absent":
                    value = "A"

                else:
                    value = ""

            elif employee.holiday_list and (
                employee.holiday_list, date_key
            ) in holiday_map:

                value = "H"

            elif current < today_date:
                value = "A"

            else:
                value = ""

            row[date_key] = value

            current += timedelta(days=1)

        data.append(row)

    return data