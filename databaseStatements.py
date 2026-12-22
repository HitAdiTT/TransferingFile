"""CREATE TABLE User
    (Name varchar(40),
    UserID  varchar(40) Primary Key,
    Age int,
    Password varchar(40),
    Type varchar(40));

CREATE TABLE Connect
    -> (User_UID varchar(40),
    -> Oversee_UID varchar(40));


CREATE TABLE Meds
(medicine_id INT PRIMARY KEY AUTO_INCREMENT,
UserID  varchar(40)
medicine_name VARCHAR(100),

category VARCHAR(50),
quantity INT,
expiry_date DATE );


NOT NEEDED:-
CREATE TABLE MedBud_MedDose
    -> (UID int,
    -> Med_Name varchar(40),
    -> Time datetime,
    -> Expiry_Date date,
    -> Dosage varchar(100));



UPDATED VERSION:-

CREATE TABLE MEDS
(medicine_id INT PRIMARY KEY AUTO_INCREMENT,
UserID  varchar(40),
medicine_name VARCHAR(100),
category VARCHAR(50),
quantity INT,
expiry_date DATE );

CREATE TABLE MEDS (
    medicine_id INT PRIMARY KEY AUTO_INCREMENT,
    UserID VARCHAR(40),
    medicine_name VARCHAR(100),
    category VARCHAR(50),
    quantityTablet INT,
    quantitySyrup INT,
    expiry_date DATE
);
"""
import CurrentLogin
import mysql.connector

#create new user:
def signup(username,password,name,age,account):



       db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="medbud",
           charset = "utf8"
    )
       cursor = db.cursor()

       cursor.execute(
           "SELECT Password FROM user WHERE Name = %s",
           (username,)
       )

       result = cursor.fetchone()
       if username == "ADMIN":
           return "This user Exists"
       if username == "" or password == "" or age == "" or name == "":
           return "Please enter all the fields"
       if age.isdigit() == False:
           return "Enter a valid age"

       if result == None:
           cursor.execute( "INSERT INTO user Values(%s,%s,%s,%s,%s)", (name,username,age,password,account))
           db.commit()

           return "0"
       else:
            return "This Username exists"
def Login(user,pwd):
    if user == "ADMIN" and pwd == "ADMIN":
        return "1"
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="medbud",
        charset = "utf8"
    )

    cursor = db.cursor()

    cursor.execute(
        "SELECT Password FROM user WHERE UserID = %s",
        (user,)
    )

    result = cursor.fetchone()
    
    if result is None:
           return "Invalid Username/password"
           
    elif result[0] == pwd:
        return "0"

    else:
        return "Invalid Username/password"

def CreateConnection(user, connector):
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="medbud",
        charset = "utf8"
    )

    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM MeDBuD_User WHERE UserID = %s",
        (connector,)
    )

    result = cursor.fetchone()
    if result == None:
        return "Invalid Username"
    if result[4] == "Self":
        return "Invalid Username"
    cursor.execute(
        "SELECT Oversee_UID FROM MedBud_Connect WHERE UserID = %s",
        (user,)
    )

    result = cursor.fetchall()
    if (connector,) in result:
        return "Connection exists"

def DestroyConnection(user, connector):
        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="password",
            database="medbud",
            charset = "utf8"
        )

        cursor = db.cursor()

        cursor.execute(
            "Delete * FROM MedBud_Connect WHERE UserID = %s and Oversee_UID = %s",
            (user,connector)
        )



def AddBatch(user_id,medicine_name,category,quantity,expiry_date):

        # Check all fields are filled
        if not medicine_name or not quantity or not expiry_date:
            return "Please fill in all fields."

        # Check category
        if category not in ("Tablet", "Syrup"):
            return " Please select a valid category."

        # Check quantity is an integer
        if not quantity.isdigit():
            return "Quantity must be an integer."

        quantity = int(quantity)

        # Set the correct quantity field
        if category == "Tablet":
            quantityTablet = quantity
            quantitySyrup = None
        else:  # Syrup
            quantityTablet = None
            quantitySyrup = quantity

        cursor.execute(
            """
            INSERT INTO MEDS
            (UserID, medicine_name, category,
             quantityTablet, quantitySyrup, expiry_date)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                medicine_name,
                category,
                quantityTablet,
                quantitySyrup,
                expiry_date
            )
        )

        db.commit()
        return "Medicine added successfully."
def inventroy():
    UID = CurrentLogin.read_login()
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="password",
        database="medbud",
        charset = "utf8"
    )

    cursor = db.cursor()

    cursor.execute(
        "Select (medicine_name,quantityTablet,quantitySyrup  category, expiry_date, medicine_id ) FROM MEDS WHERE UserID = %s",
        (UID)
    )
    result = cursor.fetchall()
    arr = []
    for i in result:
        if i[3] == "Tablet":
            arr+= (i[0],str(i[1])+" tablets", i[3],i[4])
        else:
            arr+= (i[0],str(i[2])+" ml", i[3],i[4])

    return arr
def AlterInventory(uid, name, qty,exp):
    pass
