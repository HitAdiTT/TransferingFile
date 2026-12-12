def read_login():
    f = open("currentLogin.txt", "r")
    line = f.readline().strip()
    f.close()
    return line


def clear_login():
    f = open("currentLogin.txt", "w")
    f.write("")
    f.close()


def write_login(text):
    f = open("currentLogin.txt", "w")
    print(text)
    f.write(text)
    f.close()
