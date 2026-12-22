from tkinter import *
from tkinter import ttk
from tkinter import messagebox

import subprocess
import sys
import mysql.connector
import csv
import os
from datetime import datetime

import databaseStatements
import CurrentLogin


root = Tk()
root.title("MedBud - Medicine Manager")
root.geometry("1000x600")
root.config(bg="#f2f5f7")


# -----------------------------
# DATABASE / LOGIN FUNCTIONS
# -----------------------------

def get_current_uid():
    uid = CurrentLogin.read_login()


    return uid



def get_database_connection():

    mydb = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="MedBud",
        charset = "utf8"
    )

    return mydb

def get_current_username():
    uid = get_current_uid()

    mydb = get_database_connection()
    cursor = mydb.cursor()

    cursor.execute(
        "SELECT Name FROM user WHERE UserID = %s",
        (uid,)
    )

    result = cursor.fetchone()

    cursor.close()
    mydb.close()

    if result:
        return result[0]

    return "Unknown"

# -----------------------------
# FUNCTIONS
# -----------------------------

def dashboard():

    print("Dashboard clicked")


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
# UPCOMING MEDICINES
# -----------------------------

def refresh_upcoming_medicines():

    # Clear the current table

    for item in upcoming_table.get_children():

        upcoming_table.delete(item)

    uid = get_current_uid()

    mydb = get_database_connection()

    cursor = mydb.cursor()

    cursor.execute(
        """
        SELECT Name, Time, Dose
        FROM REMINDER
        WHERE UID = %s
        """,
        (uid,)
    )

    medicines = cursor.fetchall()

    cursor.close()
    mydb.close()

    current_time = datetime.now()

    # Read today's taken records so a dose disappears from the
    # dashboard immediately after it is logged as taken.
    taken_records = []
    log_filename = "medicine_log.csv"

    if os.path.exists(log_filename):

        with open(
            log_filename,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)
            next(reader, None)  # Skip the header.

            for row in reader:

                if len(row) < 4:
                    continue

                if row[0] != str(uid):
                    continue

                if len(row) >= 5 and row[4].strip().lower() != "taken":
                    continue

                try:
                    taken_at = datetime.strptime(
                        row[3].strip(),
                        "%Y-%m-%d %H:%M:%S"
                    )
                except ValueError:
                    continue

                if taken_at.date() == current_time.date():
                    taken_records.append((row[1].strip().casefold(), taken_at))

    found = False

    for medicine in medicines:

        medicine_name = medicine[0]
        medicine_time = medicine[1]
        dosage = medicine[2]

        # -----------------------------------------
        # Time is stored as DATETIME in MySQL.
        # We only care about the time portion.
        # -----------------------------------------

        if isinstance(medicine_time, datetime):

            reminder_time = current_time.replace(
                hour=medicine_time.hour,
                minute=medicine_time.minute,
                second=0,
                microsecond=0
            )

        else:

            reminder_time = datetime.strptime(
                str(medicine_time), "%H:%M:%S"
            )

            reminder_time = current_time.replace(
                hour=reminder_time.hour,
                minute=reminder_time.minute,
                second=0,
                microsecond=0
            )

        # -----------------------------------------
        # Find the difference between the reminder
        # time and the current time.
        # -----------------------------------------

        difference = abs(
            (current_time - reminder_time).total_seconds()
        )

        # -----------------------------------------
        # Deal with midnight.
        #
        # Example:
        #
        # Current = 11:55 PM
        # Medicine = 12:10 AM
        #
        # Difference should be 15 minutes.
        # -----------------------------------------

        if difference > 12 * 60 * 60:

            difference = (
                24 * 60 * 60
                - difference
            )

        # -----------------------------------------
        # Do not show this dose if it has already
        # been logged as taken near its scheduled time.
        # This also supports multiple daily doses of
        # the same medicine at different times.
        # -----------------------------------------

        already_taken = False
        medicine_key = str(medicine_name).strip().casefold()

        for taken_name, taken_at in taken_records:

            if taken_name != medicine_key:
                continue

            taken_difference = abs(
                (taken_at - reminder_time).total_seconds()
            )

            if taken_difference > 12 * 60 * 60:
                taken_difference = 24 * 60 * 60 - taken_difference

            if taken_difference <= 30 * 60:
                already_taken = True
                break

        # -----------------------------------------
        # Show only untaken medicines due within
        # 30 minutes.
        # -----------------------------------------

        if difference <= 30 * 60 and not already_taken:

            upcoming_table.insert(
                "",
                END,
                values=(
                    medicine_name,
                    medicine_time.strftime("%H:%M")
                    if isinstance(medicine_time, datetime)
                    else str(medicine_time),
                    dosage
                )
            )

            found = True

    if not found:

        upcoming_table.insert(
            "",
            END,
            values=(
                "No medicines due",
                "",
                ""
            )
        )

    print("Upcoming medicines refreshed")


# -----------------------------
# LOG MEDICINE AS TAKEN
# -----------------------------

def log_medicine_as_taken():

    selected = upcoming_table.selection()

    if not selected:

        messagebox.showwarning(
            "Select Medicine",
            "Please select a medicine from the table first."
        )

        return

    medicine = upcoming_table.item(
        selected[0],
        "values"
    )

    medicine_name = medicine[0]
    dosage = medicine[2]

    if medicine_name == "No medicines due":

        return

    uid = get_current_uid()

    dosage = int(dosage)

    if dosage <= 0:

        messagebox.showerror(
            "Invalid Dosage",
            "The dosage must be greater than zero."
        )

        return

    mydb = get_database_connection()

    cursor = mydb.cursor()

    # -----------------------------------------
    # Find all medicines with this name
    # belonging to this user.
    #
    # Earlier expiry date comes first.
    # -----------------------------------------

    cursor.execute(
        """
        SELECT medicine_id, quantity, expiry_date
        FROM MEDS
        WHERE UserID = %s
        AND medicine_name = %s
        ORDER BY expiry_date ASC
        """,
        (
            uid,
            medicine_name
        )
    )

    medicine_rows = cursor.fetchall()

    # -----------------------------------------
    # Calculate total available quantity.
    # -----------------------------------------

    total_quantity = 0

    for row in medicine_rows:

        quantity = row[1]

        if quantity is not None:

            total_quantity += int(quantity)

    # -----------------------------------------
    # Check whether enough medicine exists.
    # -----------------------------------------

    if total_quantity < dosage:

        cursor.close()
        mydb.close()

        messagebox.showerror(
            "Insufficient Medicine",
            "There is not enough "
            + medicine_name
            + " available.\n\n"
            + "Required: "
            + str(dosage)
            + "\n"
            + "Available: "
            + str(total_quantity)
        )

        return

    # -----------------------------------------
    # Reduce the quantity.
    #
    # Start with the medicine that expires
    # earliest.
    # -----------------------------------------

    remaining = dosage

    for row in medicine_rows:

        medicine_id = row[0]
        current_quantity = row[1]

        if current_quantity is None:

            current_quantity = 0

        current_quantity = int(current_quantity)

        if current_quantity <= 0:

            continue

        if remaining <= 0:

            break

        # -------------------------------------
        # This batch contains enough medicine.
        # -------------------------------------

        if current_quantity >= remaining:

            new_quantity = (
                current_quantity
                - remaining
            )

            cursor.execute(
                """
                UPDATE MEDS
                SET quantity = %s
                WHERE medicine_id = %s
                """,
                (
                    new_quantity,
                    medicine_id
                )
            )

            remaining = 0

        # -------------------------------------
        # This batch does not contain enough.
        # Use all of it and continue to the
        # next earliest expiry.
        # -------------------------------------

        else:

            remaining = (
                remaining
                - current_quantity
            )

            cursor.execute(
                """
                UPDATE MEDS
                SET quantity = 0
                WHERE medicine_id = %s
                """,
                (medicine_id,)
            )

    # -----------------------------------------
    # Save database changes.
    # -----------------------------------------

    mydb.commit()

    cursor.close()
    mydb.close()

    # -----------------------------------------
    # Add entry to CSV file with STATUS = taken.
    # Upgrade an older CSV header if necessary.
    # -----------------------------------------

    filename = "medicine_log.csv"

    headers = [
        "UID",
        "MEDICINE NAME",
        "QTY",
        "DATE AND TIME TAKEN",
        "STATUS"
    ]

    if os.path.exists(filename):

        with open(
            filename,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            existing_rows = list(csv.reader(file))

        if existing_rows:
            old_headers = [
                heading.strip().upper()
                for heading in existing_rows[0]
            ]

            if "STATUS" not in old_headers:
                updated_rows = [headers]

                for row in existing_rows[1:]:
                    if len(row) == 4:
                        row.append("taken")
                    elif len(row) < 4:
                        continue
                    updated_rows.append(row)

                with open(
                    filename,
                    "w",
                    newline="",
                    encoding="utf-8"
                ) as file:
                    writer = csv.writer(file)
                    writer.writerows(updated_rows)

    file_exists = os.path.exists(filename)

    with open(
        filename,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists or os.path.getsize(filename) == 0:
            writer.writerow(headers)

        writer.writerow([
            uid,
            medicine_name,
            dosage,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "taken"
        ])

    messagebox.showinfo(
        "Medicine Taken",
        medicine_name
        + " has been logged as taken.\n\n"
        + "Quantity taken: "
        + str(dosage)
    )

    # Refresh the dashboard

    refresh_upcoming_medicines()

    update_statistics()


# -----------------------------
# DASHBOARD STATISTICS
# -----------------------------

def update_statistics():

    uid = get_current_uid()

    mydb = get_database_connection()

    cursor = mydb.cursor()

    # -----------------------------------------
    # TOTAL MEDICINES
    # -----------------------------------------

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM MEDS
        WHERE UserID = %s
        """,
        (uid,)
    )

    result = cursor.fetchone()

    if result is not None:

        total_medicines = result[0]

    else:

        total_medicines = 0

    total_medicines_label.config(
        text=str(total_medicines)
    )

    # -----------------------------------------
    # LOW STOCK
    # -----------------------------------------

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM MEDS
        WHERE UserID = %s
        AND quantity <= 5
        """,
        (uid,)
    )

    result = cursor.fetchone()

    if result is not None:

        low_stock = result[0]

    else:

        low_stock = 0

    low_stock_label.config(
        text=str(low_stock)
    )

    # -----------------------------------------
    # EXPIRING SOON
    # -----------------------------------------

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM MEDS
        WHERE UserID = %s
        AND expiry_date >= CURDATE()
        AND expiry_date <= DATE_ADD(
            CURDATE(),
            INTERVAL 30 DAY
        )
        """,
        (uid,)
    )

    result = cursor.fetchone()

    if result is not None:

        expiring = result[0]

    else:

        expiring = 0

    expiring_label.config(
        text=str(expiring)
    )

    cursor.close()
    mydb.close()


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

# Prevent sidebar from shrinking

sidebar.pack_propagate(False)


title = Label(
    sidebar,
    text="MeDBuD",
    font=("Rockwell Extra Bold", 28, "bold"),
    bg="#1e293b",
    fg="white"
)

title.pack(
    pady=(30, 5)
)


subtitle = Label(
    sidebar,
    text="Medicine Manager",
    font=("Arial", 12),
    bg="#1e293b",
    fg="lightgray"
)

subtitle.pack(
    pady=(0, 30)
)


# Sidebar buttons

btn_dashboard = Button(
    sidebar,
    text="  Dashboard",
    font=("Arial", 12),
    bg="#334155",
    fg="white",
    bd=1,
    anchor="w",
    command=dashboard
)

btn_dashboard.pack(
    fill=X,
    padx=15,
    pady=5
)


btn_medicines = Button(
    sidebar,
    text="  Schedule",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=medicines
)

btn_medicines.pack(
    fill=X,
    padx=15,
    pady=5
)


btn_add = Button(
    sidebar,
    text="  Add Medicine",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=add_medicine
)

btn_add.pack(
    fill=X,
    padx=15,
    pady=5
)


btn_inventory = Button(
    sidebar,
    text="  Inventory",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=inventory
)

btn_inventory.pack(
    fill=X,
    padx=15,
    pady=5
)



def clickHistroy():

    root.destroy()

    import History


btn_History = Button(
    sidebar,
    text=" History",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=clickHistroy
)

btn_History.pack(
    fill=X,
    padx=15,
    pady=5
)


# Push settings/logout towards bottom

bottom_frame = Frame(
    sidebar,
    bg="#1e293b"
)

bottom_frame.pack(
    side=BOTTOM,
    fill=X,
    pady=20
)


btn_settings = Button(
    bottom_frame,
    text="  Settings",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=2,
    anchor="w",
    command=settings
)

btn_settings.pack(
    fill=X,
    padx=15,
    pady=5
)


btn_logout = Button(
    bottom_frame,
    text="  Logout",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=2,
    anchor="w",
    command=logout
)

btn_logout.pack(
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


# Heading

heading = Label(
    main,
    text="Dashboard",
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
    text="Welcome to your medicine manager!!!",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="gray"
)

welcome.pack(
    anchor="w",
    padx=30
)
# Logged-in user details
username = get_current_username()
uid = get_current_uid()

user_label = Label(
    main,
    text=f"Logged in as: {username} | User ID: {uid}",
    font=("Arial", 11, "bold"),
    bg="#f2f5f7",
    fg="#334155"
)

user_label.pack(
    anchor="w",
    padx=30,
    pady=(5, 0)
)


# -----------------------------
# STAT BOXES
# -----------------------------

stats_frame = Frame(
    main,
    bg="#f2f5f7"
)

stats_frame.pack(
    fill=X,
    padx=30,
    pady=30
)


# Total medicines

box1 = Frame(
    stats_frame,
    bg="white",
    width=200,
    height=120
)

box1.pack(
    side=LEFT,
    padx=10
)

box1.pack_propagate(False)


Label(
    box1,
    text="Total Medicines",
    font=("Arial", 11),
    bg="white",
    fg="gray"
).pack(
    pady=(20, 5)
)


total_medicines_label = Label(
    box1,
    text="0",
    font=("Arial", 25, "bold"),
    bg="white",
    fg="#1e293b"
)

total_medicines_label.pack()


# Low stock

box2 = Frame(
    stats_frame,
    bg="white",
    width=200,
    height=120
)

box2.pack(
    side=LEFT,
    padx=10
)

box2.pack_propagate(False)


Label(
    box2,
    text="Low Stock",
    font=("Arial", 11),
    bg="white",
    fg="gray"
).pack(
    pady=(20, 5)
)


low_stock_label = Label(
    box2,
    text="0",
    font=("Arial", 25, "bold"),
    bg="white",
    fg="#dc2626"
)

low_stock_label.pack()


# Expiring

box3 = Frame(
    stats_frame,
    bg="white",
    width=200,
    height=120
)

box3.pack(
    side=LEFT,
    padx=10
)

box3.pack_propagate(False)


Label(
    box3,
    text="Expiring Soon",
    font=("Arial", 11),
    bg="white",
    fg="gray"
).pack(
    pady=(20, 5)
)


expiring_label = Label(
    box3,
    text="0",
    font=("Arial", 25, "bold"),
    bg="white",
    fg="#d97706"
)

expiring_label.pack()


# -----------------------------
# UPCOMING MEDICINES
# -----------------------------

upcoming = Frame(
    main,
    bg="white"
)

upcoming.pack(
    fill=BOTH,
    expand=True,
    padx=40,
    pady=(0, 30)
)


# -----------------------------
# UPCOMING HEADER
# -----------------------------

upcoming_header = Frame(
    upcoming,
    bg="white"
)

upcoming_header.pack(
    fill=X,
    padx=20,
    pady=(12, 5)
)


Label(
    upcoming_header,
    text="Upcoming Medicines",
    font=("Arial", 16, "bold"),
    bg="white",
    fg="#1e293b"
).pack(
    side=LEFT
)


refresh_button = Button(
    upcoming_header,
    text="Refresh / Check",
    font=("Arial", 10),
    bg="#1e293b",
    fg="white",
    command=refresh_upcoming_medicines
)

refresh_button.pack(
    side=RIGHT
)


# -----------------------------
# UPCOMING TABLE
# -----------------------------

upcoming_table_frame = Frame(
    upcoming,
    bg="white"
)

upcoming_table_frame.pack(
    fill=BOTH,
    expand=True,
    padx=20,
    pady=5
)


upcoming_columns = (
    "Medicine Name",
    "Time",
    "Dosage"
)


upcoming_table = ttk.Treeview(
    upcoming_table_frame,
    columns=upcoming_columns,
    show="headings"
)


upcoming_table.heading(
    "Medicine Name",
    text="Medicine Name"
)

upcoming_table.heading(
    "Time",
    text="Time"
)

upcoming_table.heading(
    "Dosage",
    text="Dosage"
)


upcoming_table.column(
    "Medicine Name",
    width=250
)

upcoming_table.column(
    "Time",
    width=150
)

upcoming_table.column(
    "Dosage",
    width=200
)


upcoming_table.pack(
    fill=BOTH,
    expand=True
)


# -----------------------------
# LOG MEDICINE BUTTON
# -----------------------------

log_button = Button(
    upcoming,
    text="Log Medicine as Taken",
    font=("Arial", 11),
    bg="#1e293b",
    fg="white",
    command=log_medicine_as_taken
)

log_button.pack(
    anchor="w",
    padx=20,
    pady=(5, 15)
)


# -----------------------------
# START PROGRAM
# -----------------------------

update_statistics()

refresh_upcoming_medicines()

root.mainloop()

