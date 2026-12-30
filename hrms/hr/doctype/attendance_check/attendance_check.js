// // Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
// // For license information, please see license.txt

// frappe.ui.form.on("Attendance Check", {

//     // setup(frm) {
//     //     frm.set_query("shift",function(){
//     //         let day_of_week = frappe.datetime.str_to_obj(frm.doc.time).getDay()
//     //         let weekdays = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
//     //         let current_day = weekdays[day_of_week];
//     //             return{
//     //                 filters:{
//     //                     shift_type:frm.doc.shift_type,
//     //                     attendance_location:frm.doc.attendance_location,
//     //                     ["Attendance Shift", "day", "=", current_day]
//     //                 }
//     //             }
//     //         }
//     //     )
     

//     // }
//     setup(frm) {
//         frm.set_query("shift", function () {
            
//             return {
//                 query: "hrms.hr.doctype.attendance_check.attendance_check.get_shifts_by_weekday",
//                 filters: {
//                     shift_type: frm.doc.shift_type,
//                     attendance_location: frm.doc.attendance_location,
//                     posting_date: frm.doc.posting_date
//                 }
//             };
//         });
//     },

//     posting_date(frm) {
//         frm.set_value("shift", "");
//     },

//     shift_type(frm) {
//         frm.set_value("shift", "");
//     },

//     attendance_location(frm) {
//         frm.set_value("shift", "");
//     }
// });
frappe.ui.form.on("Attendance Check", {

     refresh: async (frm) => {
        const allow_geolocation_tracking = await frappe.db.get_single_value(
            "HR Settings",
            "allow_geolocation_tracking",
        );

        if (!allow_geolocation_tracking) {
            hide_field(["fetch_geolocation", "latitude", "longitude", "geolocation"]);
            return;
        }
    

    },

    setup(frm) {
        frm.set_query("shift", function () {

            let current_day = "";

            if (frm.doc.attendance_date) {
                const weekdays = [
                    "Sunday", "Monday", "Tuesday", "Wednesday",
                    "Thursday", "Friday", "Saturday"
                ];

                current_day = weekdays[
                    frappe.datetime.str_to_obj(frm.doc.attendance_date).getDay()
                ];
            }

            return {
                query: "hrms.hr.doctype.attendance_check.attendance_check.get_shifts_by_weekday",
                filters: {
                    attendance_location: frm.doc.attendance_location,
                    day: current_day,
                    shift_schedule:frm.doc.shift_schedule
                }
            };
        });
    },

    attendance_date(frm) {
        frm.set_value("shift", "");
    },
     fetch_geolocation: (frm) => {
        hrms.fetch_geolocation(frm);
    },
});
