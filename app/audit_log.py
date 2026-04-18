import json
from hashlib import sha256

class AuditLog:
    FILE_PATH = "./logs.jsonl"

    @classmethod
    def new_entry(cls, timestamp, event, token_hash=None, vote_id=None, email=None):  # Method for adding an entry to the audit log
        with open(cls.FILE_PATH, "r") as file:
            most_recent = file.read().splitlines()[-1]
            last_entry_dict = json.loads(most_recent)  # Fetches the most recent entry for adding the previous hash
            if event == "VOTE_CAST":  # Entry added to the audit log when a vote has been cast
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "token_hash": token_hash,
                    "previous_hash": last_entry_dict["entry_hash"],
                }
            elif event == "VOTE_START":  # Entry added to the audit log when a vote has been started
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "vote_id": vote_id,
                    "previous_hash": last_entry_dict["entry_hash"],
                }
            elif event == "VOTE_END":  # Entry added to the audit log when a vote has ended
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "vote_id": vote_id,
                    "previous_hash": last_entry_dict["entry_hash"],            
                }
            elif event == "TOKEN_SENT":  # Entry added to the audit log when an email with a voting token has been sent
                entry = {
                    "index": last_entry_dict["index"] + 1,
                    "event": event,
                    "timestamp": timestamp.strftime("%Y/%m/%d, %H:%M:%S"),
                    "email_hash": sha256(email.encode()).hexdigest(),
                    "previous_hash": last_entry_dict["entry_hash"], 
                }
            else:  # Raise an error when an invalid event attempts to be added to the audit log
                raise ValueError("An Invalid Event Was Passed.")
            cls._add_to_log(entry)

    @classmethod
    def _add_to_log(cls, entry):  # Hashes the entry for the 'entry_hash' field and appends the final entry to logs.jsonl
        to_hash = json.dumps(entry).encode()
        new_hash = sha256(to_hash).hexdigest()
        entry["entry_hash"] = new_hash
        to_write = json.dumps(entry)

        with open(cls.FILE_PATH, "a") as file:
            file.write(f"\n{to_write}")

    @classmethod
    def get_logs(cls):  # Fetches the entries stored in logs.jsonl
        with open(cls.FILE_PATH, "r") as file:
            data = tuple(json.loads(line) for line in file)
            return data