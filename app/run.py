import schedule
from time import sleep
from datetime import datetime, timedelta
from paillier_backend.threshold_paillier import Paillier
import sqlalchemy as sa
import sqlalchemy.orm as so
from app import app, db
from app.models import VotingSession, VotingOption

def end_routine(session_id, paillier):  # Should switch this to oop later
    voting_options = db.session.scalars(
        sa.select(VotingOption).where(VotingOption.voting_session_id == session_id))
    for vote_option in voting_options:
        vote_option.product_ciphertexts()  # Aggregate ciphertexts
    db.session.flush()

    for vote_option in voting_options:
        vote_option.aggregate_plaintext = paillier.decrypt_ciphertext(vote_option.aggregate_ciphertext)  # Aggregate plaintexts
    
    db.session.commit()

    return schedule.CancelJob

latest_active_session = db.session.scalar(
    sa.select(VotingSession).where(datetime.now() < VotingSession.end_time))

if latest_active_session is None:
    topic = input("Topic: ")

    num_options = int(input("How many voting options? "))
    vote_options = [input("Option: ") for i in range(num_options)]

    duration = int(input("Duration (minutes): "))

    paillier_cryptosystem = Paillier()

    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=duration)

    new_vote = VotingSession(topic=topic,  # May be worth moving this into the context manager, depending on whether I reference it at a later point
                             start_time=start_time, 
                             end_time=end_time, 
                             public_g=str(paillier_cryptosystem.g),  # These have to be strings as they are too big for sqlite INTEGER 
                             public_n=str(paillier_cryptosystem.n), 
                             public_theta=str(paillier_cryptosystem.theta))
    db.session.add(new_vote)
    db.session.flush()

    for option in vote_options:
        new_option = VotingOption(option=option, voting_session_id=new_vote.id)
        db.session.add(new_option)
    db.session.commit()

    print("Voting Session Added.")

    # Wait for end of vote
    schedule.every().day.at(end_time.strftime("%H:%M:%S")).do(end_routine(new_vote.id, paillier_cryptosystem))  # This currently only works for votes that end at a later point in the same day
    while True:
        schedule.run_pending()
        sleep(1)

else:
    print("Already Active Voting Session.")
