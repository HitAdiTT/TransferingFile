from tkinter import *
from tkinter import ttk
import csv
import os
import subprocess
import sys
import mysql.connector
from datetime import datetime, timedelta
import CurrentLogin


root = Tk()
root.title("MeDBuD - Medicine History")
root.geometry("1000x600")
root.config(bg="#f2f5f7")


# -----------------------------
# CURRENT USER
# -----------------------------

#uid = "test1"
uid = CurrentLogin.read_login()


# -----------------------------
# DATABASE CONNECTION
# -----------------------------

def get_database_connection():

    mydb = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="MedBud",
        charset = "utf8"
    )

    return mydb


# -----------------------------
# FUNCTIONS
# -----------------------------

def dashboard():

    print("Dashboard clicked")
    root.destroy()


    subprocess.Popen([sys.executable, "main.py"])


def medicines():

    print("Schedule clicked")

    root.destroy()

    subprocess.Popen([sys.executable, "Schedule.py"])


def add_medicine():

    print("Add Medicine clicked")

    root.destroy()

    subprocess.Popen([sys.executable, "AddMedicine.py"])


def inventory():

    print("Inventory clicked")

    root.destroy()

    subprocess.Popen([sys.executable, "InventoryPage.py"])


def reports():

    print("Reports clicked")

    root.destroy()

    subprocess.Popen([sys.executable, "History.py"])


def settings():

    print("Settings clicked")


def logout():

    root.destroy()

    subprocess.Popen([sys.executable, "LOGIN.py"])


# -----------------------------
# FIND MISSED DOSES
# -----------------------------

def get_missed_doses():

    filename = "medicine_log.csv"

    current_time = datetime.now()
    cutoff_time = current_time - timedelta(minutes=30)

    last_taken_time = None

    # -----------------------------------------
    # 1. Find the latest intake time
    # -----------------------------------------

    if os.path.exists(filename):

        with open(
            filename,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            # Skip the CSV header.
            next(reader, None)

            for row in reader:

                if len(row) < 4:
                    continue

                # Only consider the current user's records.
                if row[0] != str(uid):
                    continue

                # If a status exists, only "taken" records
                # count as actual medicine intake.
                if len(row) >= 5:
                    if row[4].strip().lower() != "taken":
                        continue

                try:

                    taken_time = datetime.strptime(
                        row[3],
                        "%Y-%m-%d %H:%M:%S"
                    )

                except ValueError:
                    continue

                if (
                    last_taken_time is None
                    or taken_time > last_taken_time
                ):

                    last_taken_time = taken_time

    # If no previous intake exists, we cannot establish
    # the requested starting point.

    if last_taken_time is None:
        return []


    # There must be a window of at least 30 minutes.
    if last_taken_time >= cutoff_time:
        return []

    # -----------------------------------------
    # 2. Retrieve the medicine schedule
    # -----------------------------------------

    mydb = get_database_connection()
    cursor = mydb.cursor()

    try:

        cursor.execute(
            """
            SELECT Name, Time, Dose, Frequency
            FROM REMINDER
            WHERE UID = %s
            """,
            (uid,)
        )

        reminders = cursor.fetchall()

    finally:

        cursor.close()
        mydb.close()

    # -----------------------------------------
    # 3. Find doses scheduled in the time window
    # -----------------------------------------

    missed_doses = []

    for medicine in reminders:

        medicine_name = medicine[0]
        medicine_time = medicine[1]
        dosage = medicine[2]
        frequency = medicine[3]

        # Convert the stored reminder time to a time object.
        if isinstance(medicine_time, datetime):

            scheduled_time = medicine_time.time()

        elif hasattr(medicine_time, "hour"):

            # MySQL TIME columns commonly return datetime.time.
            scheduled_time = medicine_time

        else:

            scheduled_time = datetime.strptime(
                str(medicine_time),
                "%H:%M:%S"
            ).time()

        # Check each date within the time window.
        day = last_taken_time.date()

        while day <= cutoff_time.date():

            dose_datetime = datetime.combine(
                day,
                scheduled_time
            )

            # Include doses after the last intake and up to
            # 30 minutes before the current time.
            if last_taken_time < dose_datetime <= cutoff_time:

                missed_doses.append({
                    "medicine_name": medicine_name,
                    "dose": dosage,
                    "scheduled_time": dose_datetime,
                    "frequency": frequency,
                    "status": "missed"
                })

            day += timedelta(days=1)

    # Display doses in chronological order.
    missed_doses.sort(
        key=lambda item: item["scheduled_time"]
    )

    return missed_doses


# -----------------------------
# LOAD HISTORY FROM CSV
# -----------------------------

def load_history():

    # Clear the table before reloading.
    for item in history_table.get_children():
        history_table.delete(item)

    filename = "medicine_log.csv"

    # -----------------------------------------
    # 1. Load recorded medicine history
    # -----------------------------------------

    if os.path.exists(filename):

        with open(
            filename,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            # Skip the header.
            next(reader, None)

            for row in reader:

                if len(row) < 4:
                    continue

                # Only show records for the current user.
                if row[0] != str(uid):
                    continue

                medicine_name = row[1]
                dosage = row[2]
                time_taken = row[3]

                # Older CSV files may not have a status column.
                if len(row) >= 5 and row[4].strip():

                    status = row[4].strip()

                else:

                    status = "taken"

                history_table.insert(
                    "",
                    END,
                    values=(
                        medicine_name,
                        dosage,
                        status,
                        time_taken
                    )
                )

    # -----------------------------------------
    # 2. Add calculated missed doses
    # -----------------------------------------

    try:

        missed_doses = get_missed_doses()

        for dose in missed_doses:

            history_table.insert(
                "",
                END,
                values=(
                    dose["medicine_name"],
                    dose["dose"],
                    dose["status"],
                    dose["scheduled_time"].strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                )
            )

    except mysql.connector.Error as error:

        print("Could not retrieve missed doses:", error)


# -----------------------------
# SIDEBAR
# -----------------------------

sidebar = Frame(
    root,
    bg="#1e293b",
    width=220
)

sidebar.pack(
    side=LEFT,
    fill=Y
)

sidebar.pack_propagate(False)


title = Label(
    sidebar,
    text="MeDBuD",
    font=("Rockwell Extra Bold", 28, "bold"),
    bg="#1e293b",
    fg="white"
)

title.pack(pady=(30, 5))


subtitle = Label(
    sidebar,
    text="Medicine Manager",
    font=("Arial", 12),
    bg="#1e293b",
    fg="lightgray"
)

subtitle.pack(pady=(0, 30))


Button(
    sidebar,
    text="  Dashboard",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=dashboard
).pack(
    fill=X,
    padx=15,
    pady=5
)


Button(
    sidebar,
    text=" Schedule",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=medicines
).pack(
    fill=X,
    padx=15,
    pady=5
)


Button(
    sidebar,
    text="  Add Medicine",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=add_medicine
).pack(
    fill=X,
    padx=15,
    pady=5
)


Button(
    sidebar,
    text="  Inventory",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=inventory
).pack(
    fill=X,
    padx=15,
    pady=5
)


Button(
    sidebar,
    text="  History",
    font=("Arial", 12),
    bg="#334155",
    fg="white",
    bd=1,
    anchor="w",
    command=reports
).pack(
    fill=X,
    padx=15,
    pady=5
)


bottom_frame = Frame(
    sidebar,
    bg="#1e293b"
)

bottom_frame.pack(
    side=BOTTOM,
    fill=X,
    pady=20
)


Button(
    bottom_frame,
    text="  Settings",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=2,
    anchor="w",
    command=settings
).pack(
    fill=X,
    padx=15,
    pady=5
)


Button(
    bottom_frame,
    text="  Logout",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=2,
    anchor="w",
    command=logout
).pack(
    fill=X,
    padx=15,
    pady=5
)


# -----------------------------
# MAIN AREA
# -----------------------------

main = Frame(
    root,
    bg="#f2f5f7"
)

main.pack(
    side=LEFT,
    fill=BOTH,
    expand=True
)


heading = Label(
    main,
    text="Medicine History",
    font=("Arial", 25, "bold"),
    bg="#f2f5f7",
    fg="#1e293b"
)

heading.pack(
    anchor="w",
    padx=30,
    pady=(30, 5)
)


welcome = Label(
    main,
    text="View all medicine intake records",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="gray"
)

welcome.pack(
    anchor="w",
    padx=30
)


# -----------------------------
# HISTORY TABLE
# -----------------------------

history_frame = Frame(
    main,
    bg="white"
)

history_frame.pack(
    fill=BOTH,
    expand=True,
    padx=30,
    pady=30
)


columns = (
    "Medicine",
    "Dosage",
    "Status",
    "Time Taken"
)


history_table = ttk.Treeview(
    history_frame,
    columns=columns,
    show="headings"
)


history_table.heading(
    "Medicine",
    text="Medicine Name"
)

history_table.heading(
    "Dosage",
    text="Quantity Taken"
)

history_table.heading(
    "Status",
    text="Status"
)

history_table.heading(
    "Time Taken",
    text="Time Taken"
)


history_table.column(
    "Medicine",
    width=250
)

history_table.column(
    "Dosage",
    width=150,
    anchor=CENTER
)

history_table.column(
    "Status",
    width=120,
    anchor=CENTER
)

history_table.column(
    "Time Taken",
    width=250
)


scrollbar = Scrollbar(
    history_frame,
    orient=VERTICAL,
    command=history_table.yview
)

history_table.configure(
    yscrollcommand=scrollbar.set
)


scrollbar.pack(
    side=RIGHT,
    fill=Y
)

history_table.pack(
    fill=BOTH,
    expand=True
)


# -----------------------------
# LOAD HISTORY
# -----------------------------

load_history()


# -----------------------------
# RUN PROGRAM
# -----------------------------

root.mainloop()



