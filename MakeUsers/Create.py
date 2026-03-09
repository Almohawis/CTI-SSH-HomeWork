#!/usr/bin/env python3
import csv
import subprocess
import os
import sys

CSV_FILE = "users.csv"

def run_cmd(cmd):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate()
    return p.returncode, out.decode(), err.decode()

def create_user(username, password):
    # Check If The User Exists
    ret, out, err = run_cmd(["id", username])
    if ret == 0:
        print(f"User '{username}' already exists, skipping")
        return False

    try:
        subprocess.check_call(["useradd","--badname", "-m", "-s", "/bin/bash", username])

        p = subprocess.Popen(["chpasswd"], stdin=subprocess.PIPE)
        p.communicate(input=f"{username}:{password}".encode())

        subprocess.check_call(["chmod", "700", f"/home/{username}"])
        # Chage Password In The First Login
        # subprocess.check_call(["chage", "-d", "0", username])

        print(f" Created user: {username}")
        return True

    except subprocess.CalledProcessError as e:
        print(f" Failed to create {username}: {e}")
        return False


def main():
    if os.geteuid() != 0:
        print("Script Must Be Run As root")
        sys.exit(1)

    if not os.path.exists(CSV_FILE):
        print(f"CSV File '{CSV_FILE}' Not Found!")
        sys.exit(1)

    users = []
    with open(CSV_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 2:
                continue

            user = row[0].strip()
            pwd = row[1].strip()

            if not user or user.lower() in ["username", "اسم المستخدم"]:
                continue

            users.append((user, pwd))

    if not users:
        print("No valid users found in CSV")
        sys.exit(1)

    print(f"Found {len(users)} users.")

    created = 0
    for u, p in users:
        if create_user(u, p):
            created += 1

    print(f"\nDone! Created {created} users.")


if __name__ == "__main__":
    main()
