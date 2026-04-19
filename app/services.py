from humanize import naturaldelta
from datetime import datetime, timedelta
from flask import g
import sqlalchemy as sa
from app import app, db, scheduler
from app.models import VotingSession, VotingOption, VoterChoice, VoterCiphertext, VoteOptionShare
from app.paillier.threshold_paillier import Paillier
from app.paillier.encryption import encrypt
from app.mail_handling import TokenSending
from app.merkle_tree import MerkleTree
from app.audit_log import AuditLog
from app.results_handling import Results

@app.before_request
def get_current_session():  # Updates the current active vote to be in 'g' (a global namespace) so it can be quickly accessed by other parts of the code
    if "active_session" not in g:
        latest_active_session = db.session.scalar(  # Checks if the latest voting session is still active
            sa.select(VotingSession).where(datetime.now() < VotingSession.end_time))
        if latest_active_session is not None:
            g.active_session = latest_active_session
        else:
            g.active_session = None
    elif g.active_session is not None:
        if datetime.now() > g.active_session.end_time:
            g.active_session = None

def get_current_info():  # Fetches the topic and time remaining for the current vote, if active
    current_vote = g.active_session
    if current_vote is not None:
        info = {
            "topic": current_vote.topic,
            "time_remaining": naturaldelta(current_vote.end_time - datetime.now()),
        }
        return info
    return None

def get_voting_options():  # Fetches the voting options for the current voting session
    voting_options = db.session.scalars(
        sa.select(VotingOption).where(VotingOption.voting_session_id == g.active_session.id))
    return voting_options 

def start_vote(topic: str, vote_options: list, duration: int):  # Start routine after a vote commences
    paillier_cryptosystem = Paillier()  # Paillier cryptosystem initialised
    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=duration)
    new_vote = VotingSession(  # New entry to the voting_session table for the new vote
        topic=topic,
        start_time=start_time,
        end_time=end_time,
        public_g=str(paillier_cryptosystem.g),
        public_n=str(paillier_cryptosystem.n),
        public_theta=str(paillier_cryptosystem.theta)
    )
    db.session.add(new_vote)
    db.session.flush()
    AuditLog.new_entry(start_time, "VOTE_START", vote_id=new_vote.id)  # Vote start entry appended to audit log

    for option in vote_options:  # voting_option table updated to have new vote's options
        new_option = VotingOption(option=option, voting_session_id=new_vote.id)
        db.session.add(new_option)
    db.session.commit()

    TokenSending(new_vote)  # Voting tokens are sent to eligible voters' emails
    # Wait for end of vote
    scheduler.add_job(  # Adds a job that will automatically execute once the vote's end time is reached
        func=end_routine,
        trigger="date",
        run_date=end_time,
        args=[new_vote.id, paillier_cryptosystem],
        id=f"end_vote_{new_vote.id}",
    )

def end_routine(vote_id, paillier_cryptosystem):  # The job that will automatically execute when the vote's end time is reached
    with scheduler.app.app_context():
        voting_session = db.session.get(VotingSession, vote_id)

        voting_receipts = db.session.scalars(
            sa.select(VoterChoice.receipt).where(VoterChoice.voting_session_id == voting_session.id)).all()
        if not voting_receipts:  # Raise error in the event that nobody voted
            raise RuntimeError("No Votes Were Submitted.")
        merkle_tree = MerkleTree(voting_receipts)  # Merkle tree is generated and root calculated using voting receipts
        root = merkle_tree.get_root()

        voting_session.merkle_root = root
        db.session.commit()  # Updates the voting_session entry for the finished vote to include the Merkle root

        
        results = {}
        decryption_shares = {}
        voting_options = db.session.scalars(
            sa.select(VotingOption).where(VotingOption.voting_session_id == voting_session.id))
        for option in voting_options:  # Aggregates ciphertext for each vote optino and decrypts them
            option.product_ciphertexts()
            db.session.flush()
            option.aggregate_plaintext = paillier_cryptosystem.decrypt_ciphertext(int(option.aggregate_ciphertext))
            db.session.flush()

            decryption_shares[option.option] = paillier_cryptosystem.decryption_shares
            for option_share in paillier_cryptosystem.decryption_shares:  # Each decryption share is added to the vote_option_share table
                share = VoteOptionShare(
                    share_index=option_share[0],
                    decryption_share=str(option_share[1]),
                    voting_option_id=option.id,
                )
                db.session.add(share)
                db.session.flush()
            
            results[option.option] = option.aggregate_plaintext
        db.session.commit()

        AuditLog.new_entry(voting_session.end_time, "VOTE_END", vote_id=voting_session.id)  # Vote end entry appended to audit log
        Results.add_to_results(root, decryption_shares, results, voting_session.id, voting_session.end_time)  # Add vote results to results.jsonl


def add_voter_ciphertexts(vote_choice):  # Adds entries to the voter_choice table when a user casts their vote
    vote_cast = VoterChoice(voting_session_id=g.active_session.id)
    db.session.add(vote_cast)
    db.session.flush()

    voting_options = get_voting_options()

    for vote_option in voting_options:  # Calculates ciphertext based on whether the option has a 1 (vote for) or 0 (no vote)
        vote_polarity = 1 if vote_choice == vote_option.option else 0
        ciphertext = encrypt(vote_polarity)
        option_ciphertext = VoterCiphertext(
            ciphertext=str(ciphertext),
            voter_choice_id=vote_cast.id,
            voting_option_id=vote_option.id,
        )
        db.session.add(option_ciphertext)
    db.session.flush()

    vote_cast.generate_receipt()  # Generate a voting receipt for the user
    
    db.session.commit()

    return vote_cast.receipt