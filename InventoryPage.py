from tkinter import *
from tkinter import ttk
import subprocess
import sys
import CurrentLogin
import mysql
import databaseStatements


root = Tk()

root.title("MeDBuD - Medicine History")
root.geometry("1000x600")
root.config(bg="#f2f5f7")


# -----------------------------
# FUNCTIONS
# -----------------------------

def dashboard():
    print("Dashboard clicked")
    root.destroy()
    subprocess.Popen([sys.executable, "main.py"])


def medicines():
    print("Medicines clicked")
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


def search_medicine():
    search_text = search_entry.get()

    # Clear the table
    for item in table.get_children():
        table.delete(item)

    # Search through sample medicines
    for medicine in medicines:
        if search_text.lower() in medicine[0].lower():
            table.insert("", END, values=medicine)


# -----------------------------
# EDIT QUANTITY / EXPIRY
# -----------------------------

def edit_medicine():

    selected = table.selection()

    if not selected:
        print("Please select a medicine")
        return

    medicine = table.item(selected[0], "values")

    edit_window = Toplevel(root)
    edit_window.title("Edit Medicine")
    edit_window.geometry("350x250")
    edit_window.config(bg="#f2f5f7")

    Label(
        edit_window,
        text="Edit Quantity / Expiry Date",
        font=("Arial", 16, "bold"),
        bg="#f2f5f7",
        fg="#1e293b"
    ).pack(pady=15)

    Label(
        edit_window,
        text="Quantity(capsules/ml)",
        font=("Arial", 11),
        bg="#f2f5f7"
    ).pack()

    quantity_entry = Entry(
        edit_window,
        width=30,
        font=("Arial", 11)
    )
    quantity_entry.pack(pady=5)
    #important line
    quantity_entry.insert(0, (medicine[1].split(" ")[0]))


    Label(
        edit_window,
        text="Expiry Date",
        font=("Arial", 11),
        bg="#f2f5f7"
    ).pack()

    expiry_entry = Entry(
        edit_window,
        width=30,
        font=("Arial", 11)
    )
    expiry_entry.pack(pady=5)

    expiry_entry.insert(0, medicine[3])
    def save_changes():
        new_quantity = quantity_entry.get()
        new_expiry = expiry_entry.get()
    
        # Update the medicine in the database
        cursor.execute(
            """
            UPDATE meds
            SET quantity = %s, expiry_date = %s
            WHERE userid = %s AND medicine_name = %s;
            """,
            (new_quantity, new_expiry, uid, medicine[0])
        )
    
        db.commit()
    
        # Update the displayed Treeview row
        table.item(
            selected[0],
            values=(
                medicine[0],
                new_quantity,
                medicine[2],
                new_expiry
            )
        )
    
        edit_window.destroy()


    Button(
        edit_window,
        text="Save Changes",
        font=("Arial", 11),
        command=save_changes
    ).pack(pady=15)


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
    text="  Schedule",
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
    bg="#1e293b",
    fg="white",
    bd=1,
    anchor="w",
    command=add_medicine
).pack(fill=X, padx=15, pady=5)

Button(
    sidebar,
    text="  Inventory",
    font=("Arial", 12),
    bg="#334155",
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
    text="Inventory",
    font=("Arial", 25, "bold"),
    bg="#f2f5f7",
    fg="#1e293b"
)
heading.pack(anchor="w", padx=30, pady=(30, 5))


welcome = Label(
    main,
    text="View stock of your Medicines",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="gray"
)
welcome.pack(anchor="w", padx=30)


# -----------------------------
# SEARCH BAR
# -----------------------------

search_frame = Frame(main, bg="#f2f5f7")
search_frame.pack(anchor="w", padx=30, pady=(20, 5))

search_entry = Entry(
    search_frame,
    width=30,
    font=("Arial", 12)
)
search_entry.pack(side=LEFT, padx=(0, 10))

search_button = Button(
    search_frame,
    text="Search",
    font=("Arial", 11),
    command=search_medicine
)
search_button.pack(side=LEFT)


# -----------------------------
# MEDICINE TABLE
# -----------------------------

columns = ("Medicine Name", "Quantity", "Category", "Expiry")

table = ttk.Treeview(
    main,
    columns=columns,
    show="headings"
)

table.heading("Medicine Name", text="Medicine Name")
table.heading("Quantity", text="Quantity")
table.heading("Category", text="Category")
table.heading("Expiry", text="Expiry")

table.column("Medicine Name", width=220)
table.column("Quantity", width=100)
table.column("Category", width=150)
table.column("Expiry", width=150)

table.pack(
    fill=BOTH,
    expand=True,
    padx=30,
    pady=20
)


# -----------------------------
# SAMPLE MEDICINE DATA
# -----------------------------
#comment these lines
db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="medbud",
    charset = "utf8"
    )
cursor = db.cursor()
uid = CurrentLogin.read_login()
cursor.execute("SELECT medicine_name, quantity, category, expiry_date FROM meds WHERE userid = %s;", (uid,))

medicines = cursor.fetchall()

####UNCOMMENT THIS LINE
#medicines = databaseStatements.inventroy()



# -----------------------------
# ADD DATA TO TABLE
# -----------------------------

for medicine in medicines:
    table.insert("", END, values=medicine)


# -----------------------------
# EDIT BUTTON
# -----------------------------

edit_button = Button(
    main,
    text="Edit Quantity/Expiry Date",
    font=("Arial", 11),
    bg="#1e293b",
    fg="white",
    command=edit_medicine
)

edit_button.pack(
    anchor="w",
    padx=30,
    pady=(0, 15)
)


# -----------------------------
# RUN PROGRAM
# -----------------------------

root.mainloop()


