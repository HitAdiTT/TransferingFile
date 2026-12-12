from tkinter import *
from tkinter import ttk
import databaseStatements
import CurrentLogin
import subprocess
import sys

root = Tk()
root.title("MeDBuD - Account Creation")
root.geometry("600x750")
root.configure(bg="#EAF4F8")


# ---------------- TITLE ----------------

label1 = Label(
    root,
    text="MeDBuD ACCOUNT CREATION",
    font=("Arial", 30, "bold"),
    fg="#0B4F6C",
    bg="#EAF4F8"
)
label1.pack(pady=(30, 5))

subtitle = Label(
    root,
    text="Create your MedBud account",
    font=("Calibri", 15),
    fg="#4F6D7A",
    bg="#EAF4F8"
)
subtitle.pack(pady=(0, 20))


# ---------------- ACCOUNT CREATION BOX ----------------

account_frame = Frame(
    root,
    bg="white",
    padx=40,
    pady=25
)
account_frame.pack()


# ---------------- USERNAME ----------------

labelU = Label(
    account_frame,
    text="Username",
    font=("Arial", 11, "bold"),
    fg="#333333",
    bg="white"
)
labelU.pack(anchor="w")

username_entry = Entry(
    account_frame,
    width=30,
    font=("Arial", 11),
    bd=1,
    relief="solid"
)
username_entry.pack(pady=(5, 15), ipady=6)


# ---------------- PASSWORD ----------------

labelP = Label(
    account_frame,
    text="Password",
    font=("Arial", 11, "bold"),
    fg="#333333",
    bg="white"
)
labelP.pack(anchor="w")

password_entry = Entry(
    account_frame,
    width=30,
    font=("Arial", 11),
    bd=1,
    relief="solid",
    show="*"
)
password_entry.pack(pady=(5, 25), ipady=6)


# ---------------- USER DETAILS ----------------

label2 = Label(
    account_frame,
    text="USER DETAILS",
    font=("Arial", 15, "bold"),
    fg="#0B4F6C",
    bg="white"
)
label2.pack(pady=(5, 20))


# ---------------- NAME ----------------

labelN = Label(
    account_frame,
    text="Name",
    font=("Arial", 11, "bold"),
    fg="#333333",
    bg="white"
)
labelN.pack(anchor="w")

name_entry = Entry(
    account_frame,
    width=30,
    font=("Arial", 11),
    bd=1,
    relief="solid"
)
name_entry.pack(pady=(5, 15), ipady=6)


# ---------------- AGE ----------------

labelA = Label(
    account_frame,
    text="Age",
    font=("Arial", 11, "bold"),
    fg="#333333",
    bg="white"
)
labelA.pack(anchor="w")

age_entry = Entry(
    account_frame,
    width=30,
    font=("Arial", 11),
    bd=1,
    relief="solid"
)
age_entry.pack(pady=(5, 15), ipady=6)


# ---------------- ACCOUNT TYPE ----------------
"""

labelSAT = Label(
    account_frame,
    text="Select Account Type",
    font=("Arial", 11, "bold"),
    fg="#333333",
    bg="white"
)
labelSAT.pack(anchor="w")

account_types = ["Self"]

account_type = ttk.Combobox(
    account_frame,
    values=account_types,
    state="readonly",
    width=27,
    font=("Arial", 11)
)
account_type.pack(pady=(5, 20), ipady=5)
account_type.set("Select account type")
"""
error_label = Label(
    account_frame,
    text="",
    fg="red",
    bg="white"
)
error_label.pack()


# ---------------- SIGN UP BUTTON ----------------

def signup():
    username = username_entry.get()
    password = password_entry.get()
    name = name_entry.get()
    age = age_entry.get()
    #account = account_type.get()
    account = "Self"
    r = databaseStatements.signup(username,password,name,age,account)
    if r == "0":
        CurrentLogin.write_login(username)
        root.destroy()
        import main
        pass
    else:
        error_label.config(text=r)






SignB = Button(
    account_frame,
    text="CREATE ACCOUNT",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#0B7A75",
    activebackground="#095E5A",
    activeforeground="white",
    width=25,
    bd=0,
    pady=8,
    cursor="hand2",
    command=signup
)
SignB.pack()
def loginpg():
    root.destroy()
    subprocess.Popen([sys.executable, "LOGIN.py"])
LB = Button(
    account_frame,
    text="Go to Login",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#0B7A75",
    activebackground="#095E5A",
    activeforeground="white",
    width=25,
    bd=0,
    pady=8,
    cursor="hand2",
    command=loginpg
)
LB.pack(pady=(10, 0))

# ---------------- FOOTER ----------------

footer = Label(
    root,
    text="© MedBud | Medicine Management System",
    font=("Calibri", 9),
    fg="#6B7C85",
    bg="#EAF4F8"
)
footer.pack(pady=20)


root.mainloop()
