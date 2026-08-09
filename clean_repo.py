import os
import shutil

# List of accidental junk files and folders created by terminal paste errors
junk_items = [
    "cd",
    "del",
    "git",
    "main",
    "notepad",
    "sqlite3",
    "validator",
    "Error",
    "Success",
    "code",
    "financials.db",
    "sys",
    "'''import",
    "'DB_PATH",
    "'from",
    "'import",
    "+",
    "=",
    "code.replace('DB_PATH'",
    "code.replace('from'",
    "f.read()",
]

print("Cleaning up stray repository files...")
for item in junk_items:
  if os.path.isfile(item):
    try:
      os.remove(item)
      print(f"Deleted file: {item}")
    except Exception as e:
      print(f"Could not delete {item}: {e}")
  elif os.path.isdir(item):
    try:
      shutil.rmtree(item)
      print(f"Deleted directory: {item}")
    except Exception as e:
      print(f"Could not delete directory {item}: {e}")

print("Repository cleanup script finished successfully.")