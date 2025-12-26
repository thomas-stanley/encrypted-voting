import schedule
import json
from humanize import naturaldelta
from datetime import datetime, timedelta
from time import sleep
from Crypto.Random import random
from flask import g
import sqlalchemy as sa
from app import app, db
from app.models import VotingSession, VotingOption, VoterChoice, VoterCiphertext, VoteOptionShare
from app.paillier.threshold_paillier import Paillier
from app.paillier.encryption import encrypt
from app.merkle_tree import MerkleTree
from app.audit_log import AuditLog

@app.before_request
def get_current_session():
    if "active_session" not in g:
        latest_active_session = db.session.scalar(
            sa.select(VotingSession).where(datetime.now() < VotingSession.end_time))
        if latest_active_session is not None:
            g.active_session = latest_active_session
        else:
            g.active_session = None
    elif g.active_session is not None:
        if datetime.now() > g.active_session.end_time:
            g.active_session = None

def get_current_info():
    current_vote = g.active_session
    if current_vote is not None:
        info = {
            "topic": current_vote.topic,
            "time_remaining": naturaldelta(current_vote.end_time - datetime.now()),
        }
        return info
    return None

def get_voting_options():
    voting_options = db.session.scalars(
        sa.select(VotingOption).where(VotingOption.voting_session_id == g.active_session.id))
    return voting_options 

def start_vote(topic: str, vote_options: list, duration: int):
    paillier_cryptosystem = Paillier()
    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=duration)
    new_vote = VotingSession(topic=topic,
                            start_time=start_time,
                            end_time=end_time,
                            public_g=str(paillier_cryptosystem.g),  # Have to be strings as they are too big for SQLite INTEGER
                            public_n=str(paillier_cryptosystem.n),
                            public_theta=str(paillier_cryptosystem.theta))
    db.session.add(new_vote)
    db.session.flush()
    AuditLog.new_entry(start_time, "VOTE_START", vote_id=new_vote.id)

    for option in vote_options:
        new_option = VotingOption(option=option, voting_session_id=new_vote.id)
        db.session.add(new_option)
    db.session.commit()

    # Wait for end of vote
    schedule.every(duration).minutes.do(end_routine, new_vote, paillier_cryptosystem)
    sleep(duration * 60)  # Sleep until end of vote, for preventing some random error, 1 second can just be added to it if needed
    schedule.run_pending()

def end_routine(voting_session, paillier_cryptosystem):
    print(f"end routine running at {datetime.now()}")

    voting_receipts = db.session.scalars(
        sa.select(VoterChoice.receipt).where(VoterChoice.voting_session_id == voting_session.id)).all()
    if not voting_receipts:
        raise ValueError("No Votes Were Submitted.")
    random.shuffle(voting_receipts)  # Shuffle to break link from timestamps in audit log
    merkle_tree = MerkleTree(voting_receipts)
    root = merkle_tree.get_root()
    
    results = {}
    decryption_shares = {}
    voting_options = db.session.scalars(
        sa.select(VotingOption).where(VotingOption.voting_session_id == voting_session.id))
    for option in voting_options:
        option.product_ciphertexts()
        db.session.flush()
        option.aggregate_plaintext = paillier_cryptosystem.decrypt_ciphertext(int(option.aggregate_ciphertext))
        print(option.aggregate_plaintext)
        db.session.flush()

        decryption_shares[option.option] = paillier_cryptosystem.decryption_shares
        print("Reached here")
        for option_share in paillier_cryptosystem.decryption_shares:
            print(option_share)
            share = VoteOptionShare(
                share_index=option_share[0],
                decryption_share=str(option_share[1]),
                voting_option_id=option.id,
            )
            db.session.add(share)
            db.session.flush()
            print("Share added")
        
        print("Pushing aggregate plaintext")
        results[option.option] = option.aggregate_plaintext
        print("Plaintext pushed")
    db.session.commit()

    AuditLog.new_entry(voting_session.end_time, "VOTE_END", vote_id=voting_session.id)
    add_to_results(root, decryption_shares, results, voting_session.id, voting_session.end_time)

    return schedule.CancelJob

def add_to_results(root_hash, decryption_shares, vote_results, vote_id, end_time):
    FILE_PATH = "./results.jsonl"
    dict_info = {
        "vote_id": vote_id,
        "end_time": end_time.strftime("%Y/%m/%d, %H:%M:%S"),
        "root_hash": root_hash,
        "decryption_shares": decryption_shares,
        "results": vote_results,
    }
    to_write = json.dumps(dict_info)
    with open(FILE_PATH, "a") as file:
        file.write(f"\n{to_write}")

def add_voter_ciphertexts(vote_choice):
    vote_cast = VoterChoice(voting_session_id=g.active_session.id)  # Creates Voter Choice row
    db.session.add(vote_cast)
    db.session.flush()

    voting_options = get_voting_options()

    for vote_option in voting_options:
        vote_polarity = 1 if vote_choice == vote_option.option else 0
        ciphertext = encrypt(vote_polarity)
        option_ciphertext = VoterCiphertext(ciphertext=str(ciphertext),
                                            voter_choice_id=vote_cast.id,
                                            voting_option_id=vote_option.id)
        db.session.add(option_ciphertext)
    db.session.flush()

    vote_cast.generate_receipt()
    
    db.session.commit()

    return vote_cast.receipt