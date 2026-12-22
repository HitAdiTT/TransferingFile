from tkinter import *
from tkinter import ttk, messagebox
import Database2
import CurrentLogin
import subprocess
import sys
from datetime import datetime
import mysql.connector

root = Tk()
root.title("MeDBuD - Medicine Schedule")
root.geometry("1000x600")
root.config(bg="#f2f5f7")

uid = CurrentLogin.read_login()


# -----------------------------
# FUNCTIONS
# -----------------------------

def validate_time(time_text, parent):
    """Accept only a valid 24-hour HH:MM:SS time."""
    try:
        datetime.strptime(time_text, "%H:%M:%S")
        if len(time_text) != 8:
            raise ValueError
        return True
    except ValueError:
        messagebox.showerror(
            "Invalid Time",
            "Please enter time in HH:MM:SS format (24-hour clock).\n\n"
            "Examples: 09:30:00, 14:30:00, 23:59:59",
            parent=parent
        )
        return False


def dashboard():
    root.destroy()
    subprocess.Popen([sys.executable, "main.py"])


def medicines():
    print("Medicines clicked")


def add_medicine():
    root.destroy()
    subprocess.Popen([sys.executable, "AddMedicine.py"])


def inventory():
    root.destroy()
    subprocess.Popen([sys.executable, "InventoryPage.py"])


def reports():
    root.destroy()
    subprocess.Popen([sys.executable, "History.py"])


def settings():
    print("Settings clicked")


def logout():
    root.destroy()
    subprocess.Popen([sys.executable, "LOGIN.py"])


# -----------------------------
# SIDEBAR
# -----------------------------

sidebar = Frame(root, bg="#1e293b", width=220)
sidebar.pack(side=LEFT, fill=Y)
sidebar.pack_propagate(False)

Label(
    sidebar,
    text="MeDBuD",
    font=("Rockwell Extra Bold", 28, "bold"),
    bg="#1e293b",
    fg="white"
).pack(pady=(30, 5))

Label(
    sidebar,
    text="Medicine Manager",
    font=("Arial", 12),
    bg="#1e293b",
    fg="lightgray"
).pack(pady=(0, 30))

Button(
    sidebar, text="  Dashboard", font=("Arial", 12),
    bg="#1e293b", fg="white", bd=1, anchor="w",
    command=dashboard
).pack(fill=X, padx=15, pady=5)

Button(
    sidebar, text="  Schedule", font=("Arial", 12),
    bg="#334155", fg="white", bd=1, anchor="w",
    command=medicines
).pack(fill=X, padx=15, pady=5)

Button(
    sidebar, text="  Add Medicine", font=("Arial", 12),
    bg="#1e293b", fg="white", bd=1, anchor="w",
    command=add_medicine
).pack(fill=X, padx=15, pady=5)

Button(
    sidebar, text="  Inventory", font=("Arial", 12),
    bg="#1e293b", fg="white", bd=1, anchor="w",
    command=inventory
).pack(fill=X, padx=15, pady=5)

Button(
    sidebar, text="  History", font=("Arial", 12),
    bg="#1e293b", fg="white", bd=1, anchor="w",
    command=reports
).pack(fill=X, padx=15, pady=5)

bottom_frame = Frame(sidebar, bg="#1e293b")
bottom_frame.pack(side=BOTTOM, fill=X, pady=20)

Button(
    bottom_frame, text="  Settings", font=("Arial", 12),
    bg="#1e293b", fg="white", bd=2, anchor="w",
    command=settings
).pack(fill=X, padx=15, pady=5)

Button(
    bottom_frame, text="  Logout", font=("Arial", 12),
    bg="#1e293b", fg="white", bd=2, anchor="w",
    command=logout
).pack(fill=X, padx=15, pady=5)


# -----------------------------
# MAIN AREA
# -----------------------------

main = Frame(root, bg="#f2f5f7")
main.pack(side=LEFT, fill=BOTH, expand=True)

Label(
    main,
    text="Schedule",
    font=("Arial", 25, "bold"),
    bg="#f2f5f7",
    fg="#1e293b"
).pack(anchor="w", padx=30, pady=(30, 5))

Label(
    main,
    text="View your schedule of medicines",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="gray"
).pack(anchor="w", padx=30)


# -----------------------------
# SCHEDULE TABLE
# -----------------------------

schedule_frame = Frame(main, bg="#f2f5f7")
schedule_frame.pack(fill=BOTH, expand=True, padx=30, pady=30)

columns = ("Medicine", "Dosage", "Time")
schedule_table = ttk.Treeview(
    schedule_frame,
    columns=columns,
    show="headings",
    height=12
)

schedule_table.heading("Medicine", text="Medicine")
schedule_table.heading("Dosage", text="Dosage")
schedule_table.heading("Time", text="Time")

schedule_table.column("Medicine", width=250)
schedule_table.column("Dosage", width=200)
schedule_table.column("Time", width=200)
schedule_table.pack(fill=BOTH, expand=True)


# -----------------------------
# LOAD DATA FROM DATABASE
# -----------------------------

schedules = Database2.get_reminders(uid)
for schedule in schedules:
    schedule_table.insert("", END, values=schedule)


# -----------------------------
# DELETE SCHEDULE
# -----------------------------

def delete_schedule():
    selected = schedule_table.selection()
    if not selected:
        messagebox.showwarning(
            "Select Schedule",
            "Please select a schedule to delete.",
            parent=root
        )
        return

    item = selected[0]
    values = schedule_table.item(item, "values")

    if not messagebox.askyesno(
        "Confirm Delete",
        f"Delete the schedule for {values[0]} at {values[2]}?",
        parent=root
    ):
        return

    try:
        Database2.delete_reminder(uid, values[0], values[1], values[2])
        schedule_table.delete(item)
        messagebox.showinfo("Deleted", "Schedule deleted successfully.", parent=root)
    except Exception as err:
        messagebox.showerror(
            "Database Error",
            f"Could not delete the schedule.\n\n{err}",
            parent=root
        )


# -----------------------------
# EDIT SCHEDULE
# -----------------------------

def edit_schedule():
    selected = schedule_table.selection()
    if not selected:
        messagebox.showwarning(
            "Select Schedule",
            "Please select a schedule to edit.",
            parent=root
        )
        return

    item = selected[0]
    values = schedule_table.item(item, "values")
    old_name, old_dose, old_time = values[0], values[1], values[2]

    edit_window = Toplevel(root)
    edit_window.title("Edit Schedule")
    edit_window.geometry("400x320")
    edit_window.config(bg="#f2f5f7")
    edit_window.transient(root)
    edit_window.grab_set()

    Label(
        edit_window,
        text="Edit Medicine Schedule",
        font=("Arial", 16, "bold"),
        bg="#f2f5f7",
        fg="#1e293b"
    ).pack(pady=(18, 12))

    Label(edit_window, text=f"Medicine: {old_name}", font=("Arial", 11), bg="#f2f5f7").pack(pady=4)

    Label(edit_window, text="Dosage:", font=("Arial", 11), bg="#f2f5f7").pack()
    dosage_entry = Entry(edit_window, width=30)
    dosage_entry.pack(pady=5)
    dosage_entry.insert(0, old_dose)

    Label(edit_window, text="Time:", font=("Arial", 11), bg="#f2f5f7").pack()
    time_entry = Entry(edit_window, width=30)
    time_entry.pack(pady=5)
    time_entry.insert(0, old_time)

    Label(
        edit_window,
        text="Format: HH:MM:SS (24-hour format, e.g. 14:30:00)",
        font=("Arial", 9),
        bg="#f2f5f7",
        fg="gray"
    ).pack(pady=(0, 6))

    def save_changes():
        new_dose = dosage_entry.get().strip()
        new_time = time_entry.get().strip()

        if not new_dose or not new_time:
            messagebox.showwarning(
                "Missing Details",
                "Please enter both dosage and time.",
                parent=edit_window
            )
            return

        if not validate_time(new_time, edit_window):
            return

        try:
            Database2.update_reminder(
                uid,
                old_name,
                old_dose,
                old_time,
                new_dose,
                new_time
            )

            schedule_table.item(
                item,
                values=(old_name, new_dose, new_time)
            )
            messagebox.showinfo(
                "Success",
                "Medicine schedule updated successfully.",
                parent=edit_window
            )
            edit_window.destroy()

        except Exception as err:
            messagebox.showerror(
                "Database Error",
                f"Could not update the schedule.\n\n{err}",
                parent=edit_window
            )

    Button(
        edit_window,
        text="Save Changes",
        font=("Arial", 11, "bold"),
        bg="#1e293b",
        fg="white",
        command=save_changes
    ).pack(pady=12)


# -----------------------------
# ADD SCHEDULE
# -----------------------------

def add_schedule():
    add_window = Toplevel(root)
    add_window.title("Add Medicine Schedule")
    add_window.geometry("400x370")
    add_window.config(bg="#f2f5f7")
    add_window.transient(root)
    add_window.grab_set()

    Label(
        add_window,
        text="Add New Schedule",
        font=("Arial", 18, "bold"),
        bg="#f2f5f7",
        fg="#1e293b"
    ).pack(pady=18)

    Label(add_window, text="Medicine:", font=("Arial", 11), bg="#f2f5f7").pack()
    medicine_entry = Entry(add_window, width=30)
    medicine_entry.pack(pady=5)

    Label(add_window, text="Dosage:", font=("Arial", 11), bg="#f2f5f7").pack()
    dosage_entry = Entry(add_window, width=30)
    dosage_entry.pack(pady=5)

    Label(add_window, text="Time:", font=("Arial", 11), bg="#f2f5f7").pack()
    time_entry = Entry(add_window, width=30)
    time_entry.pack(pady=5)

    Label(
        add_window,
        text="Format: HH:MM:SS (24-hour format, e.g. 14:30:00)",
        font=("Arial", 9),
        bg="#f2f5f7",
        fg="gray"
    ).pack(pady=(0, 6))

    def save_new():
        name = medicine_entry.get().strip()
        dose = dosage_entry.get().strip()
        time_text = time_entry.get().strip()

        if not name or not dose or not time_text:
            messagebox.showwarning(
                "Missing Details",
                "Please enter the medicine, dosage, and time.",
                parent=add_window
            )
            return

        if not validate_time(time_text, add_window):
            return

        # Check whether the medicine exists before scheduling it
        def get_database_connection():
            mydb = mysql.connector.connect(
                host="localhost",
                user="root",
                password="password",
                database="MedBud",
                charset = "utf8"
            )
            return mydb
        def medicine_exists(uid, name):
            mydb = get_database_connection()
            cursor = mydb.cursor()
        
            cursor.execute(
                "SELECT * FROM meds WHERE UserID = %s AND medicine_name = %s",
                (uid, name)
            )
        
            result = cursor.fetchone()
        
            cursor.close()
            mydb.close()
        
            if result:
                return True
            else:
                return False
        if not medicine_exists(uid, name):
            messagebox.showerror(
                "Medicine Not Found",
                "This medicine does not exist in your medicine list. "
                "Please add the medicine first.",
                parent=add_window
            )
            return

        try:
            Database2.add_reminder(uid, name, dose, time_text)
            schedule_table.insert("", END, values=(name, dose, time_text))
            messagebox.showinfo(
                "Success",
                "Medicine schedule added successfully!",
                parent=add_window
            )
            add_window.destroy()

        except Exception as err:
            messagebox.showerror(
                "Database Error",
                f"Could not save the schedule.\n\n{err}",
                parent=add_window
            )

    Button(
        add_window,
        text="Add Schedule",
        font=("Arial", 11, "bold"),
        bg="#1e293b",
        fg="white",
        command=save_new
    ).pack(pady=15)


# -----------------------------
# ACTION BUTTONS
# -----------------------------

button_frame = Frame(main, bg="#f2f5f7")
button_frame.pack(pady=(0, 20))

Button(
    button_frame,
    text="Add Schedule",
    font=("Arial", 11, "bold"),
    bg="#1e293b",
    fg="white",
    command=add_schedule
).pack(side=LEFT, padx=8)

Button(
    button_frame,
    text="Edit Schedule",
    font=("Arial", 11, "bold"),
    bg="#1e293b",
    fg="white",
    command=edit_schedule
).pack(side=LEFT, padx=8)

Button(
    button_frame,
    text="Delete Schedule",
    font=("Arial", 11, "bold"),
    bg="#1e293b",
    fg="white",
    command=delete_schedule
).pack(side=LEFT, padx=8)


# -----------------------------
# RUN PROGRAM
# -----------------------------

root.mainloop()
