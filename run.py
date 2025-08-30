from datetime import datetime, timedelta
from paillier_backend.threshold_paillier import Paillier
from config import Config
import sqlalchemy as sa
import sqlalchemy.orm as so
from app.models import VotingSession

engine = sa.create_engine(Config.SQLALCHEMY_DATABASE_URI)

topic = input("Topic: ")
"""
num_options = int(input("How many voting options? "))
options = []
for i in range(num_options):
    options.append(input("Option: "))
"""
duration = int(input("Duration (minutes): "))

paillier_cryptosystem = Paillier()

start_time = datetime.now()
end_time = start_time + timedelta(minutes=duration)

new_vote = VotingSession(topic=topic, 
                        start_time=start_time, 
                        end_time=end_time, 
                        public_g=str(paillier_cryptosystem.g),  # These have to be strings as they are too big for sqlite INTEGER 
                        public_n=str(paillier_cryptosystem.n), 
                        public_theta=str(paillier_cryptosystem.theta))

with so.Session(engine) as session:
    session.add(new_vote)
    session.commit()
