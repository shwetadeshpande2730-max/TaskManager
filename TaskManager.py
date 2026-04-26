import csv
import hashlib
import os
import secrets

taskArray = []
currentUser = ""
script_dir = os.path.dirname(os.path.abspath(__file__))

def start_menu():
    try:
        while True:
            print("\nSelect Option")
            i = int(input("1. Register \n2. Login \n3. Exit\n"))

            if i == 1:
                register()
            elif i == 2:
                if login():
                    load_tasks()
                    main_menu()
            elif i == 3:
                print("Exiting...")
                break
            else:
                print("Invalid choice")
    except ValueError:
        print("Please enter a valid number.")



def main_menu():
    global currentUser, taskArray
    try:
        while True:
            print("\nSelect Option")
            i = int(input(
                "1. Add Task \n2. View Tasks \n3. Mark as Completed \n4. Delete Task \n5. Logout\n"
            ))

            if i == 1:
                add_task()
            elif i == 2:
                view_tasks()
            elif i == 3:
                mark_as_completed()
            elif i == 4:
                delete_task()
            elif i == 5:
                print("Logged out.")
                currentUser = ""
                taskArray = []
                break
            else:
                print("Invalid choice")
    except ValueError:
        print("Please enter a valid number.")



def hash_password(password):
    salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("ascii"), 100000
    )
    return salt + ":" + key.hex()


def verify_password(password, stored):
    try:
        salt, key_hex = stored.split(":", 1)
    except ValueError:
        return False
    key = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("ascii"), 100000
    )
    return key.hex() == key_hex


def register():
    file_path = os.path.join(script_dir, "users.csv")
    if not os.path.exists(file_path):
        with open(file_path, "w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(["username", "password_hash"])

    username = input("Choose a username : ").strip()
    if not username:
        print("Username cannot be empty.")
        return
    password = input("Choose a password : ")
    if not password:
        print("Password cannot be empty.")
        return

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["username"] == username:
                print("That username is already taken.")
                return

    password_hash = hash_password(password)
    with open(file_path, "a", newline="", encoding="utf-8") as file:
        csv.writer(file).writerow([username, password_hash])
    print("Registration successful. You can log in now.")


def login():
    global currentUser
    file_path = os.path.join(script_dir, "users.csv")
    if not os.path.exists(file_path):
        print("No users registered yet.")
        return False

    username = input("Username : ").strip()
    password = input("Password : ")

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["username"] == username:
                if verify_password(password, row["password_hash"]):
                    print("Welcome, " + username + "!")
                    currentUser = username
                    return True
                print("Incorrect password.")
                return False
    print("User not found.")
    return False


def load_tasks():
    global taskArray
    taskArray = []
    file_path = os.path.join(script_dir, "tasks.csv")
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["username"] == currentUser:
                    taskArray.append({
                        "TaskId": int(row["task_id"]),
                        "Description": row["description"],
                        "Status": row["status"],
                    })
        print("Tasks loaded successfully")
    except FileNotFoundError:
        print("No saved tasks found.")


def add_task():
    global taskArray
    description = input("Enter task description : ").strip()
    if not description:
        print("Description cannot be empty.")
        return
    next_id = 1
    if taskArray:
        next_id = max(t["TaskId"] for t in taskArray) + 1
    taskArray.append({
        "TaskId": next_id,
        "Description": description,
        "Status": "Pending",
    })
    save()
    print("Task added (ID " + str(next_id) + ", status: Pending).")


def view_tasks():
    print("\n--- Task List ---")
    print("\nTask ID\t\tDescription\t\tStatus")
    print("----------------------------------------------------------------------")
    for t in sorted(taskArray, key=lambda x: x["TaskId"]):
        print(
            str(t["TaskId"]) + "\t\t" + t["Description"] + "\t\t" + t["Status"]
        )


def mark_as_completed():
    try:
        tid = int(input("Enter task ID to mark as completed : "))
    except ValueError:
        print("Please enter a valid number.")
        return
    for t in taskArray:
        if t["TaskId"] == tid:
            t["Status"] = "Completed"
            save()
            print("Task " + str(tid) + " marked as Completed.")
            return
    print("No task with that ID for your account.")


def delete_task():
    global taskArray
    try:
        tid = int(input("Enter task ID to delete : "))
    except ValueError:
        print("Please enter a valid number.")
        return
    for i, t in enumerate(taskArray):
        if t["TaskId"] == tid:
            taskArray.pop(i)
            save()
            print("Task " + str(tid) + " deleted.")
            return
    print("No task with that ID for your account.")


def save():
    file_path = os.path.join(script_dir, "tasks.csv")
    other_rows = []
    if os.path.exists(file_path):
        with open(file_path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["username"] != currentUser:
                    other_rows.append(row)

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["username", "task_id", "description", "status"])
        for row in other_rows:
            writer.writerow([
                row["username"],
                row["task_id"],
                row["description"],
                row["status"],
            ])
        for t in taskArray:
            writer.writerow([
                currentUser,
                t["TaskId"],
                t["Description"],
                t["Status"],
            ])


start_menu()
