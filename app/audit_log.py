import json
from datetime import datetime
from hashlib import sha256

class AuditLog:
    FILE_PATH = "./logs.jsonl"

    @classmethod
    def add_entry(cls, token_hash, timestamp):  # In the future it may be worth adding the voting topic to the entry
        with open(cls.FILE_PATH, "r") as file:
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

        with open(cls.FILE_PATH, "a") as file:
            file.write(f"\n{to_write}")
    
    @classmethod
    def get_logs(cls):
        with open(cls.FILE_PATH, "r") as file:
            data = tuple(json.loads(line) for line in file)
            return data