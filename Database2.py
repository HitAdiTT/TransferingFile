import mysql.connector


# -----------------------------
# DATABASE CONNECTION
# -----------------------------

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",
    database="medbud",
    charset = "utf8"
)

cursor = db.cursor()


# -----------------------------
# ADD ROW
# -----------------------------

def add_reminder(uid, name, dose, time):

    cursor.execute(
        """
        INSERT INTO Reminder
        (UID, Name, Dose, Time)
        VALUES (%s, %s, %s, %s)
        """,
        (uid, name, dose, time)
    )

    db.commit()


# -----------------------------
# REMOVE ROW
# -----------------------------

def delete_reminder(uid, name, dose, time):

    cursor.execute(
        """
        DELETE FROM Reminder
        WHERE UID = %s
        AND Name = %s
        AND Dose = %s
        AND Time = %s
        """,
        (uid, name, dose, time)
    )

    db.commit()


# -----------------------------
# UPDATE ROW
# -----------------------------

def update_reminder(uid, name, old_dose, old_time,
                    new_dose, new_time):

    cursor.execute(
        """
        UPDATE Reminder
        SET Dose = %s,
            Time = %s
        WHERE UID = %s
        AND Name = %s
        AND Dose = %s
        AND Time = %s
        """,
        (
            new_dose,
            new_time,
            uid,
            name,
            old_dose,
            old_time
        )
    )

    db.commit()
# -----------------------------
# GET ALL REMINDERS OF A USER
# -----------------------------

def get_reminders(uid):

    cursor.execute(
        """
        SELECT Name, Dose, Time
        FROM Reminder
        WHERE UID = %s
        """,
        (uid,)
    )

    return cursor.fetchall()
