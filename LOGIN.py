from tkinter import *
import databaseStatements
import CurrentLogin
import mysql.connector
import subprocess
import sys

root = Tk()
root.title("MeDBuD - Login")
root.geometry("500x650")
root.configure(bg="#EAF4F8")

# ---------------- TITLE ----------------

label1 = Label(
    root,
    text="MeDBuD",
    font=("Rockwell Extra Bold", 30, "bold"),
    fg="#0B4F6C",
    bg="#EAF4F8"
)
label1.pack(pady=(40, 5))

subtitle = Label(
    root,
    text="Your Medicine Management System",
    font=("Arial", 15),
    fg="#4F6D7A",
    bg="#EAF4F8"
)
subtitle.pack(pady=(0, 25))

# ---------------- LOGIN BOX ----------------

login_frame = Frame(
    root,
    bg="white",
    padx=40,
    pady=30
)
login_frame.pack()

# ---------------- USERNAME ----------------

labelU = Label(
    login_frame,
    text="Username",
    font=("Arial", 15, "bold"),
    fg="#333333",
    bg="white"
)
labelU.pack(anchor="w")

username = Entry(
    login_frame,
    width=32,
    font=("Arial", 11),
    bd=1,
    relief="solid"
)
username.pack(pady=(5, 15), ipady=6)

# ---------------- PASSWORD ----------------

labelP = Label(
    login_frame,
    text="Password",
    font=("Arial", 15, "bold"),
    fg="#333333",
    bg="white"
)
labelP.pack(anchor="w")

password = Entry(
    login_frame,
    width=32,
    font=("Arial", 11),
    bd=1,
    relief="solid",
    show="*"
)
password.pack(pady=(5, 25), ipady=6)

# ---Error Label---
error_label = Label(
    login_frame,
    text="",
    fg="red",
    bg="white"
)
error_label.pack()


def login():
    user = username.get()
    pwd = password.get()
    
    r = databaseStatements.Login(user,pwd)
    if r == "0":
        error_label.config(text="")
        root.destroy()
        CurrentLogin.write_login(user)
        import main
    elif r == "1":
        error_label.config(text="")
        root.destroy()
        import AdminPage
        
    else:
        error_label.config(text=r)






# ---------------- LOGIN BUTTON ----------------

LogB = Button(
    login_frame,
    text="LOGIN",
    font=("Arial", 14, "bold"),
    fg="white",
    bg="#0B7A75",
    activebackground="#095E5A",
    activeforeground="white",
    width=25,
    bd=0,
    pady=8,
    cursor="hand2",
    command=login

)
LogB.pack()

# ---------------- SIGN UP BUTTON ----------------
def signup():
    root.destroy()
    subprocess.Popen([sys.executable, "SIGNUP.py"])
SignB = Button(
    login_frame,
    text="SIGN UP",
    font=("Arial", 14, "bold"),
    fg="#0B7A75",
    bg="white",
    activeforeground="#095E5A",
    activebackground="white",
    width=25,
    bd=1,
    relief="solid",
    pady=6,
    cursor="hand2",
    command=signup
)
SignB.pack(pady=(10, 0))

# ---------------- FOOTER ----------------

footer = Label(
    root,
    text="© MedBud | Medicine Management System",
    font=("Calibri", 9),
    fg="#6B7C85",
    bg="#EAF4F8"
)
footer.pack(pady=25)

root.mainloop()



