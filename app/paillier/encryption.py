from Crypto.Random import random
from flask import g

def encrypt(M):  # M should be integer
    voting_session = g.active_session

    n, g_maths = int(voting_session.public_n), int(voting_session.public_g)


    n, g_maths = int(n), int(g_maths)
    n_squared = n ** 2

    x = random.randint(1, n - 1)
    ciphertext = (pow(g_maths, M, n_squared) * pow(x, n, n_squared)) % n_squared
    return ciphertext
