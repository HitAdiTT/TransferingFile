from tkinter import *
from tkinter import ttk, messagebox
import subprocess
import sys
import mysql.connector


root = Tk()
root.title("MedBud - Medicine Manager")
root.geometry("1000x600")
root.config(bg="#f2f5f7")


# -----------------------------
# DATABASE
# -----------------------------

def get_database_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="MedBud",
        charset = "utf8"
    )


# -----------------------------
# FUNCTIONS
# -----------------------------

def dashboard():
    root.destroy()
    subprocess.Popen([sys.executable, "AdminPAge.py"])


def logout():
    root.destroy()
    subprocess.Popen([sys.executable, "LOGIN.py"])


def load_users():
    """Load users from the actual MySQL user table."""

    for item in user_table.get_children():
        user_table.delete(item)

    mydb = None
    cursor = None

    try:
        mydb = get_database_connection()
        cursor = mydb.cursor()

        cursor.execute("""
            SELECT UserID, Name, Age
            FROM user
            ORDER BY Name
        """)

        users = cursor.fetchall()
        print(users)

        for user_id, name, age in users:
            # Store the actual UserID as the Treeview item ID.
            # It is not displayed as a separate column.
            user_table.insert(
                "",
                END,
                iid=str(user_id),
                values=(
                    user_id,
                    name if name is not None else "",
                    age if age is not None else ""
                )
            )

        status_label.config(
            text=f"Total users: {len(users)}"
        )

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Error",
            f"Could not load users from the database.\n\n{err}"
        )

    finally:
        if cursor:
            cursor.close()

        if mydb and mydb.is_connected():
            mydb.close()


def delete_user():
    """Delete a user's medicines, reminders, and account."""

    selected = user_table.selection()

    if not selected:
        messagebox.showwarning(
            "No User Selected",
            "Please select a user to delete."
        )
        return

    # Get the actual UserID stored in the selected row.
    user_id = selected[0]

    row_values = user_table.item(selected[0], "values")
    username = row_values[0]

    confirm = messagebox.askyesno(
        "Confirm User Deletion",
        f"Are you sure you want to delete '{username}'?\n\n"
        "The following records will be deleted:\n"
        "- Medicines\n"
        "- Reminders\n"
        "- User account\n\n"
        "This action cannot be undone."
    )

    if not confirm:
        return

    mydb = None
    cursor = None

    try:
        mydb = get_database_connection()
        mydb.start_transaction()
        cursor = mydb.cursor()

        # 1. Delete medicines belonging to this user.
        cursor.execute(
            "DELETE FROM meds WHERE UserID = %s",
            (user_id,)
        )

        # 2. Delete reminders belonging to this user.
        cursor.execute(
            "DELETE FROM reminder WHERE UID = %s",
            (user_id,)
        )

        # 3. Delete the user account last.
        cursor.execute(
            "DELETE FROM user WHERE UserID = %s",
            (user_id,)
        )

        if cursor.rowcount == 0:
            mydb.rollback()

            messagebox.showwarning(
                "User Not Found",
                "This user no longer exists in the database."
            )

            load_users()
            return

        # Commit all three deletions together.
        mydb.commit()

        messagebox.showinfo(
            "User Deleted",
            f"User '{username}' and their associated records "
            "were deleted successfully."
        )

        # Refresh the displayed list.
        load_users()

    except mysql.connector.Error as err:
        if mydb and mydb.is_connected():
            mydb.rollback()

        messagebox.showerror(
            "Deletion Failed",
            "The user could not be deleted.\n\n"
            f"Database error:\n{err}\n\n"
            "The transaction was rolled back."
        )

    finally:
        if cursor:
            cursor.close()

        if mydb and mydb.is_connected():
            mydb.close()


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


# Dashboard button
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
btn_dashboard.pack(fill=X, padx=15, pady=5)


# Bottom sidebar
bottom_frame = Frame(sidebar, bg="#1e293b")
bottom_frame.pack(side=BOTTOM, fill=X, pady=20)


# Logout button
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
btn_logout.pack(fill=X, padx=15, pady=5)


# -----------------------------
# MAIN AREA
# -----------------------------

main = Frame(root, bg="#f2f5f7")
main.pack(side=LEFT, fill=BOTH, expand=True)


heading = Label(
    main,
    text="ADMIN Dashboard",
    font=("Arial", 25, "bold"),
    bg="#f2f5f7",
    fg="#1e293b"
)
heading.pack(anchor="w", padx=30, pady=(30, 5))


welcome = Label(
    main,
    text="Admin User Controls",
    font=("Arial", 12),
    bg="#f2f5f7",
    fg="gray"
)
welcome.pack(anchor="w", padx=30)


# -----------------------------
# USER TABLE
# -----------------------------

table_frame = Frame(main, bg="#f2f5f7")
table_frame.pack(
    fill=BOTH,
    expand=True,
    padx=30,
    pady=20
)


user_table = ttk.Treeview(
    table_frame,
    columns=("UserID", "Username", "Age"),
    show="headings",
    selectmode="browse"
)

user_table.heading("UserID", text="UserID")
user_table.heading("Username", text="Username")
user_table.heading("Age", text="Age")

user_table.column("UserID", width=150)
user_table.column("Username", width=250)
user_table.column("Age", width=100)


# Scrollbar
scrollbar = ttk.Scrollbar(
    table_frame,
    orient=VERTICAL,
    command=user_table.yview
)

user_table.configure(
    yscrollcommand=scrollbar.set
)

user_table.pack(
    side=LEFT,
    fill=BOTH,
    expand=True
)

scrollbar.pack(
    side=RIGHT,
    fill=Y
)


# -----------------------------
# ACTION BUTTONS
# -----------------------------

button_frame = Frame(main, bg="#f2f5f7")
button_frame.pack(pady=(0, 10))


refresh_button = Button(
    button_frame,
    text="Refresh Users",
    font=("Arial", 12),
    bg="#475569",
    fg="white",
    bd=1,
    command=load_users
)
refresh_button.pack(side=LEFT, padx=5)


delete_button = Button(
    button_frame,
    text="Delete User",
    font=("Arial", 12),
    bg="#334155",
    fg="white",
    bd=1,
    command=delete_user
)
delete_button.pack(side=LEFT, padx=5)


# Status label
status_label = Label(
    main,
    text="",
    font=("Arial", 10),
    bg="#f2f5f7",
    fg="gray"
)
status_label.pack(pady=(0, 15))


# -----------------------------
# LOAD USERS ON STARTUP
# -----------------------------

load_users()

root.mainloop()
