import json

class Results:
    FILE_PATH = "./results.jsonl"

    @classmethod
    def get_results(cls):  # Fetch past voting results stored in results.jsonl
        with open(cls.FILE_PATH, "r") as file:
            data = tuple(json.loads(line) for line in file)
            return data

    @classmethod
    def add_to_results(cls, root_hash, decryption_shares, vote_results, vote_id, end_time):  # Add a finished vote entry to results.jsonl
        dict_info = {
            "vote_id": vote_id,
            "end_time": end_time.strftime("%Y/%m/%d, %H:%M:%S"),
            "root_hash": root_hash,
            "decryption_shares": decryption_shares,
            "results": vote_results,
        }
        to_write = json.dumps(dict_info)
        with open(cls.FILE_PATH, "a") as file:
            file.write(f"{to_write}\n")