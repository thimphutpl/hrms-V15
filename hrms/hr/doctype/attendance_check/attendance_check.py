
# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import nowtime, get_time,nowdate,getdate
from datetime import datetime, timedelta
from hrms.hr.utils import (
	set_geolocation_from_coordinates,

)



class AttendanceCheck(Document):

	def validate(self):
		self.set_geolocation()
		# CHECK IN
		if self.workflow_state == "Check In":

			if not self.check_in_time or str(self.check_in_time) == "0:00:00":
				self.check_in_time = nowtime()
				self.check_in_date = nowdate()

			if self.shift:
				shift = frappe.get_doc("Shift", self.shift)

				start_time = get_time(shift.start_time)
				check_in_time = get_time(self.check_in_time)

				if check_in_time > start_time:
					self.late_entry=1
					if not self.late_check_in_reason:
						frappe.throw(
							"You are late! Please provide a Late Check In Reason.",
							title="Late Check In"
						)
				else:
					self.late_entry = 0

		# CHECK OUT
		if self.workflow_state == "Check Out":

			if not self.check_out_time or str(self.check_out_time) == "0:00:00":
				self.check_out_time = nowtime()
				self.check_out_date = nowdate()

			if self.shift:
				shift = frappe.get_doc("Shift", self.shift)

				end_time = get_time(shift.end_time)
				check_out_time = get_time(self.check_out_time)
				check_out_grace_period = shift.check_out_grace_period
				threshold_time = (
				datetime.combine(getdate(), end_time)
					+ timedelta(minutes=check_out_grace_period)
				).time()


				if check_out_time < end_time:
					self.early_exit=1
					if not self.early_check_out_reason:
						frappe.throw(
							"You are checking out early! Please provide an Early Check Out Reason.",
							title="Early Check Out"
						)
				else:
					self.early_exit=0
			
			self.workflow_state = "Waiting for verification"
			if self.check_in_time and self.check_out_time:
				self.calculate_working_hours()
				self.update_attendance_status()

			   

	def on_submit(self):
		# self.calculate_working_hours()
		# self.update_attendance_status()
		self.create_attendance()
		
	def calculate_working_hours(self):
		check_in_time = self.check_in_time
		check_out_time = self.check_out_time
		self.morning_extra_work = 0
		self.evening_extra_work = 0
		self.late_entry_hours = 0
		self.early_exit_hours = 0
		if (
			not check_in_time
			or not check_out_time
			or str(check_in_time) == "0:00:00"
			or str(check_out_time) == "0:00:00"
		):
			self.working_hour = 0
			return
		check_in = datetime.combine(
			datetime.today().date(),
			get_time(check_in_time)
		)
		check_out = datetime.combine(
			datetime.today().date(),
			get_time(check_out_time)
		)
		# Handle overnight shifts
		if check_out < check_in:
			check_out += timedelta(days=1)
		difference = check_out - check_in
		self.working_hour = round(
			difference.total_seconds() / 3600,
			2
		)

		shift = frappe.get_doc("Shift", self.shift)

		shift_start = datetime.combine(
			check_in.date(),
			get_time(shift.start_time)
		)

		shift_end = datetime.combine(
			check_in.date(),
			get_time(shift.end_time)
		)

		# Handle overnight shift
		if shift_end <= shift_start:
			shift_end += timedelta(days=1)

		# Morning Extra Work
		if check_in < shift_start:
			morning_extra = min(shift_start, check_out) - check_in

			self.morning_extra_work = round(
				max(0, morning_extra.total_seconds()) / 3600, 2
			)

		# Evening Extra Work
		if check_out > shift_end:
			evening_extra = check_out - max(shift_end, check_in)

			self.evening_extra_work = round(
				max(0, evening_extra.total_seconds()) / 3600, 2
			)
		# Late Entry Hours
		if check_in > shift_start:
			self.late_entry_hours = round(
				(check_in - shift_start).total_seconds() / 3600, 2
			)

		# Early Exit Hours
		if check_out < shift_end:
			self.early_exit_hours = round(
				(shift_end - check_out).total_seconds() / 3600, 2
			)
	def update_attendance_status(self):
		if not self.shift:
			return
		shift = frappe.get_doc("Shift", self.shift)
		working_hour = self.working_hour or 0
		present_threshold = shift.working_hours_threshold_for_present or 0
		half_day_threshold = shift.working_hours_threshold_for_half_day or 0
		absent_threshold = shift.working_hours_threshold_for_absent or 0
		if working_hour >= present_threshold:
			self.status = "Present"
		elif working_hour >= half_day_threshold:
			self.status = "Half Day"
		elif working_hour >= absent_threshold:
			self.status = "Absent"
		else:
			self.status = "Absent"
	def create_attendance(self):
		attendance = frappe.new_doc("Attendance")
		attendance.update({
			"employee": self.employee,
			"attendance_date": self.attendance_date,
			"status": self.status,
			"working_hours": self.working_hour,
			"shift": self.shift,
			"late_entry": self.late_entry,
			"late_hours": self.late_entry_hours,
			"early_exit": self.early_exit,
			"early_exit_hours": self.early_exit_hours,
			"morning_extra_hours": self.morning_extra_work,
			"overtime_hours": self.evening_extra_work,
			"in_time": self.check_in_time,
			"check_in_date":self.check_in_date,
			"check_out_date":self.check_out_date,
			"out_time": self.check_out_time,
			"late_reason":self.late_check_in_reason,
			"early_exit_reason": self.early_check_out_reason,
		})
		attendance.insert(ignore_permissions=True)
		
		self.update_attendance_in_checkins(attendance.name,attendance.status)

		frappe.msgprint(
			f"Attendance created successfully: {attendance.name}",
			title="Success",
			indicator="green"
		)
		attendance.submit()


	def update_attendance_in_checkins(self, attendance_id: str, status: str):

		frappe.db.set_value(
			"Attendance Check",
			self.name,
			{
				"attendance": attendance_id,
				"status": status
			}
		)



	@frappe.whitelist()
	def set_geolocation(self):
		set_geolocation_from_coordinates(self)	
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_shifts_by_weekday(doctype, txt, searchfield, start, page_len, filters):

	return frappe.db.sql("""
		SELECT DISTINCT s.name
		FROM `tabShift` s
		INNER JOIN `tabAssignment Rule Day` ats
			ON ats.parent = s.name
		WHERE
			s.docstatus < 2
			AND s.attendance_location = %(attendance_location)s
			AND ats.day = %(day)s
			AND s.shift_schedule=%(shift_schedule)s
			AND s.name LIKE %(txt)s
		ORDER BY s.name
		LIMIT %(start)s, %(page_len)s
	""", {
		"attendance_location": filters.get("attendance_location"),
		"day": filters.get("day"),
		"shift_schedule":filters.get("shift_schedule"),
		"txt": f"%{txt}%",
		"start": start,
		"page_len": page_len
	})