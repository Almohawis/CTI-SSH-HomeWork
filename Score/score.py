import os
import re
from openpyxl import Workbook

HOME_DIR = "/home"
OUTPUT_FILE = "sshd_exam_results.xlsx"

def evaluate_config(path):
    try:
        with open(path, "r") as f:
            lines = f.readlines()
    except Exception as e:
        return 0, f"Cannot read file: {e}"

    active_ports = []
    commented_ports = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        
        if stripped.startswith("#"):
            match = re.search(r"Port\s+(\d+)", stripped, re.IGNORECASE)
            if match:
                commented_ports.append(int(match.group(1)))
            continue

        
        match = re.match(r"Port\s+(\d+)", stripped, re.IGNORECASE)
        if match:
            active_ports.append(int(match.group(1)))

    
    if len(active_ports) != 1:
        return 0, f"Invalid Port count ({len(active_ports)})"

    port = active_ports[0]

    
    if port == 22:
        return 0, "Still Port 22"

    
    if not active_ports and commented_ports:
        return 0, "Only commented Port"

    return 1, f"Valid Port {port}"


wb = Workbook()
ws = wb.active
ws.title = "Results"

ws.append(["User", "Score", "Details"])

for user in os.listdir(HOME_DIR):
    user_home = os.path.join(HOME_DIR, user)

    if not os.path.isdir(user_home):
        continue

    config_path = os.path.join(user_home, "etc/ssh/sshd_config")

    if not os.path.exists(config_path):
        ws.append([user, 0, "sshd_config missing"])
        continue

    score, details = evaluate_config(config_path)
    ws.append([user, score, details])

wb.save(OUTPUT_FILE)

print("Saved:", OUTPUT_FILE)
