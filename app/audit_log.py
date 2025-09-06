import json
from datetime import datetime
from hashlib import sha256

class AuditLog:
    def __init__(self):
        self.FILE_PATH = "./logs.jsonl"

    def add_entry(self, token_hash, timestamp):
        with open(self.FILE_PATH, "r") as file:
            most_recent = file.read().splitlines()[-1]  # Will need improving if the file ever gets very big
            last_entry_dict = json.loads(most_recent)
            new_entry = {
                "index": last_entry_dict["index"] + 1,
                "event": "VOTE_CAST",
                "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                "token_hash": token_hash,
                "previous_hash": last_entry_dict["entry_hash"]
            }

        to_hash = json.dumps(new_entry).encode()
        new_hash = sha256(to_hash).hexdigest()
        new_entry["entry_hash"] = new_hash
        to_write = json.dumps(new_entry)

        with open(self.FILE_PATH, "a") as file:
            file.write(to_write)