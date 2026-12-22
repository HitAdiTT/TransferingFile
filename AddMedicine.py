from tkinter import *
from tkinter import ttk
from tkinter import messagebox
import subprocess
import sys
import mysql.connector
import CurrentLogin
from datetime import datetime, date

root = Tk()

root.title("MeDBuD - Medicine History")
root.geometry("1000x600")
root.config(bg="#f2f5f7")


# -----------------------------
# DATABASE
# -----------------------------

#uid = "test1"
uid = CurrentLogin.read_login()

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
    print("Schedule clicked!!!")
    root.destroy()
    subprocess.Popen([sys.executable, "Schedule.py"])



def add_medicine():
    print("Add Medicine clicked")

    medicine = medicine_name.get()
    medicine_category = category.get()
    medicine_quantity = quantity.get()
    medicine_expiry = expiry_date.get()

    # Check if any field is empty
    if medicine == "" or medicine_category == "" or medicine_quantity == "" or medicine_expiry == "":
        messagebox.showwarning(
            "Missing Details",
            "Please enter all medicine details."
        )
        return

    # Check quantity
    try:
        medicine_quantity = int(medicine_quantity)
    except ValueError:
        messagebox.showerror(
            "Invalid Quantity",
            "Quantity must be a number."
        )
        return

    # Validate expiry date format and actual date
    try:
        medicine_expiry = datetime.strptime(
            medicine_expiry, "%Y-%m-%d"
        ).date()
    except ValueError:
        messagebox.showerror(
            "Invalid Expiry Date",
            "Please enter a valid date in YYYY-MM-DD format.\n"
            "Example: 2027-12-25"
        )
        return

    # Prevent expiry dates beyond the current date
    if medicine_expiry < date.today():
        messagebox.showwarning(
            "Invalid Expiry Date",
            "Expiry date cannot be earlier than today's date."
        )
        return

    # Connect to database
    # Connect to database
    mydb = get_database_connection()
    cursor = mydb.cursor()
    
    try:
        # Check whether the medicine already exists for this user
        cursor.execute(
            """
            SELECT 1
            FROM MEDS
            WHERE UserID = %s AND medicine_name = %s
            """,
            (uid, medicine)
        )
    
        if cursor.fetchone():
            messagebox.showwarning(
                "Duplicate Medicine",
                "This medicine already exists in your inventory."
            )
            return
    
        # Insert medicine
        sql = """
            INSERT INTO MEDS
            (UserID, medicine_name, category, quantity, expiry_date)
            VALUES (%s, %s, %s, %s, %s)
        """





    
   

        values = (
            uid,
            medicine,
            medicine_category,
            medicine_quantity,
            medicine_expiry
        )

        cursor.execute(sql, values)
        mydb.commit()

    finally:
        cursor.close()
        mydb.close()

    messagebox.showinfo(
        "Medicine Added",
        "Medicine added successfully!"
    )

    # Clear the fields
    medicine_name.delete(0, END)
    category.set("")
    quantity.delete(0, END)
    expiry_date.delete(0, END)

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
# SIDEBAR
# -----------------------------

sidebar = Frame(root, bg="#1e293b", width=220)
sidebar.pack(side=LEFT, fill=Y)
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
).pack(fill=X, padx=15, pady=5)


Button(
    sidebar,
    text=" Schedule",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=medicines
).pack(fill=X, padx=15, pady=5)


Button(
    sidebar,
    text="  Add Medicine",
    font=("Arial", 12),
    bg="#334155",
    fg="white",
    bd=1,
    anchor="w",
    command=add_medicine
).pack(fill=X, padx=15, pady=5)


Button(
    sidebar,
    text="  Inventory",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=inventory
).pack(fill=X, padx=15, pady=5)


Button(
    sidebar,
    text="  History",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=reports
).pack(fill=X, padx=15, pady=5)


# -----------------------------
# BOTTOM SIDEBAR
# -----------------------------

bottom_frame = Frame(sidebar, bg="#1e293b")
bottom_frame.pack(side=BOTTOM, fill=X, pady=20)


Button(
    bottom_frame,
    text="  Settings",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=2,
    anchor="w",
    command=settings
).pack(fill=X, padx=15, pady=5)


Button(
    bottom_frame,
    text="  Logout",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white",
    bd=2,
    anchor="w",
    command=logout
).pack(fill=X, padx=15, pady=5)


# -----------------------------
# MAIN AREA
# -----------------------------

main = Frame(root, bg="#f2f5f7")
main.pack(side=LEFT, fill=BOTH, expand=True)


heading = Label(
    main,
    text="Add Medicine",
    font=("Arial", 25, "bold"),
    bg="#f2f5f7",
    fg="#1e293b"
)
heading.pack(anchor="w", padx=30, pady=(30, 5))


welcome = Label(
    main,
    text="Enter the details of your medicine",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="gray"
)
welcome.pack(anchor="w", padx=30)


# -----------------------------
# MEDICINE FORM
# -----------------------------

form = Frame(main, bg="#f2f5f7")
form.pack(anchor="w", padx=30, pady=30)


# Medicine Name

Label(
    form,
    text="Medicine Name",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="#1e293b"
).grid(row=0, column=0, sticky="w", pady=10)

medicine_name = Entry(
    form,
    width=35,
    font=("Arial", 12)
)
medicine_name.grid(row=0, column=1, padx=20, pady=10)


# Category

Label(
    form,
    text="Category",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="#1e293b"
).grid(row=1, column=0, sticky="w", pady=10)

category = ttk.Combobox(
    form,
    values=[
        "Tablet",
        "Syrup",
    ],
    state="readonly",
    width=33,
    font=("Arial", 12)
)
category.grid(row=1, column=1, padx=20, pady=10)


# Quantity

Label(
    form,
    text="Quantity",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="#1e293b"
).grid(row=2, column=0, sticky="w", pady=10)

quantity = Entry(
    form,
    width=35,
    font=("Arial", 12)
)
quantity.grid(row=2, column=1, padx=20, pady=10)


# Expiry Date

Label(
    form,
    text="Expiry Date",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="#1e293b"
).grid(row=3, column=0, sticky="w", pady=10)

expiry_date = Entry(
    form,
    width=35,
    font=("Arial", 12)
)
expiry_date.grid(row=3, column=1, padx=20, pady=10)

Label(
    form,
    text="Format: YYYY-MM-DD",
    font=("Arial", 9),
    bg="#f2f5f7",
    fg="gray"
).grid(row=4, column=1, sticky="w", padx=20)


# -----------------------------
# ADD BUTTON
# -----------------------------

Button(
    form,
    text="Add Medicine",
    font=("Arial", 12, "bold"),
    bg="#1e293b",
    fg="white",
    padx=20,
    pady=8,
    bd=0,
    command=add_medicine
).grid(row=5, column=1, sticky="w", padx=20, pady=25)


root.mainloop()
