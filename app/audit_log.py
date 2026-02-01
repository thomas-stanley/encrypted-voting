import json
from hashlib import sha256

class AuditLog:
    FILE_PATH = "./logs.jsonl"

    @classmethod
    def new_entry(cls, timestamp, event, token_hash=None, vote_id=None, email=None):  # In the future it may be worth adding the voting topic to the entry
        with open(cls.FILE_PATH, "r") as file:
            most_recent = file.read().splitlines()[-1]  # Will need improving if the file ever gets very big
            last_entry_dict = json.loads(most_recent)
            if event == "VOTE_CAST":
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "token_hash": token_hash,
                    "previous_hash": last_entry_dict["entry_hash"],
                }
            elif event == "VOTE_START":
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "vote_id": vote_id,
                    "previous_hash": last_entry_dict["entry_hash"],
                }
            elif event == "VOTE_END":
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "vote_id": vote_id,
                    "previous_hash": last_entry_dict["entry_hash"],            
                }
            elif event == "TOKEN_SENT":
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "email_hash": sha256(email.encode()).hexdigest(),
                    "previous_hash": last_entry_dict["entry_hash"], 
                }
            else:
                raise ValueError("An Invalid Event Was Passed.")
            cls._add_to_log(entry)

    @classmethod
    def _add_to_log(cls, entry):
        to_hash = json.dumps(entry).encode()
        new_hash = sha256(to_hash).hexdigest()
        entry["entry_hash"] = new_hash
        to_write = json.dumps(entry)

        with open(cls.FILE_PATH, "a") as file:
            file.write(f"\n{to_write}")

    @classmethod
    def get_logs(cls):
        with open(cls.FILE_PATH, "r") as file:
            data = tuple(json.loads(line) for line in file)
            return data