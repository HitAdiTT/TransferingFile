import pickle
import os

FILE = "meddose.dat"


def add_medicine(uid, medicine_name, schedule):
    if os.path.exists(FILE):
        f = open(FILE, "rb")
        data = pickle.load(f)
        f.close()
    else:
        data = {}

    if uid not in data:
        data[uid] = {}

    data[uid][medicine_name] = schedule

    f = open(FILE, "wb")
    pickle.dump(data, f)
    f.close()


def read_medicine(uid, medicine_name):
    if not os.path.exists(FILE):
        return None

    f = open(FILE, "rb")
    data = pickle.load(f)
    f.close()

    if uid in data and medicine_name in data[uid]:
        return data[uid][medicine_name]

    return None


def update_medicine(uid, medicine_name, new_schedule):
    if not os.path.exists(FILE):
        return False

    f = open(FILE, "rb")
    data = pickle.load(f)
    f.close()

    if uid not in data or medicine_name not in data[uid]:
        return False

    data[uid][medicine_name] = new_schedule

    f = open(FILE, "wb")
    pickle.dump(data, f)
    f.close()

    return True
