import random
from datetime import datetime, timedelta
import re

# ------------------------
# Generate Logs with Guaranteed Correlation
# ------------------------
def generate_logs(file_path="system.log", num_entries=20):
    users = ["alice", "bob", "charlie", "david"]
    start_time = datetime.now() - timedelta(hours=1)
    lines = []

    # Add failed + success for each user
    for user in users:
        ts = start_time.strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{ts} WARNING Failed login for user {user}")
        start_time += timedelta(minutes=1)
        ts = start_time.strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{ts} INFO User {user} logged in")
        start_time += timedelta(minutes=1)

    # Add more random logs ensuring each failed login is followed by success
    while len(lines) < num_entries:
        user = random.choice(users)
        ts = start_time.strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{ts} WARNING Failed login for user {user}")
        start_time += timedelta(minutes=1)
        ts = start_time.strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{ts} INFO User {user} logged in")
        start_time += timedelta(minutes=1)

    lines = lines[:num_entries]

    with open(file_path, "w") as f:
        f.write("\n".join(lines))

    print(f"✅ Generated {len(lines)} log entries in {file_path}")
    return file_path

# ------------------------
# Read Logs
# ------------------------
def read_logs(file_path):
    events = []
    with open(file_path, "r") as f:
        for line in f:
            line = line.strip()
            match = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (\w+) (.+)", line)
            if match:
                ts_str, level, msg = match.groups()
                ts = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
                events.append((ts, level, msg))
    return events

# ------------------------
# Correlate Events
# ------------------------
def correlate_events(events):
    failed_logins = {}
    alerts = []

    for ts, level, msg in events:
        if "Failed login" in msg:
            user = msg.split()[-1]
            failed_logins.setdefault(user, []).append(ts)
        elif "logged in" in msg:
            user = msg.split()[-1]
            if user in failed_logins and failed_logins[user]:
                for fail_time in failed_logins[user]:
                    delta = ts - fail_time
                    alerts.append(f"⚠️  User {user} had failed login at {fail_time} before successful login at {ts} (Δ {delta})")
                failed_logins[user] = []
    return alerts

# ------------------------
# Main Program
# ------------------------
if __name__ == "__main__":
    log_file = generate_logs()
    events = read_logs(log_file)
    alerts = correlate_events(events)

    print("\n=== Log File Contents ===")
    with open(log_file) as f:
        print(f.read())

    if alerts:
        print("\n=== Security Alerts ===")
        for alert in alerts:
            print(alert)
    else:
        print("\nNo correlated events found.")
