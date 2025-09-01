from datetime import datetime, timedelta
from paillier_backend.threshold_paillier import Paillier
from config import Config
import sqlalchemy as sa
import sqlalchemy.orm as so
from app.models import VotingSession, VotingOption


engine = sa.create_engine(Config.SQLALCHEMY_DATABASE_URI)
Session = so.sessionmaker(engine)

with Session() as session:
    latest_active_session = session.scalar(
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

    with Session() as session:
        session.add(new_vote)
        session.flush()

        for option in vote_options:
            new_option = VotingOption(option=option, voting_session_id=new_vote.id)
            session.add(new_option)
        session.commit()
    print("Voting Session Added.")
else:
    print("Already Active Voting Session.")
