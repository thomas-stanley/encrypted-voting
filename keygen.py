from Crypto.Random import random
from utilities import generate_prime

def generate_keys():  # This seems to work and is much faster.
    p, q = generate_prime(), generate_prime()  # Default prime length is 2048 bits

    n = p * q
    n_squared = n ** 2
    m = (p - 1) * (q - 1)

    beta, a, b = random.randint(1, n - 1), random.randint(1, n - 1), random.randint(1, n - 1)

    g = (pow(n + 1, a, n_squared) * pow(b, n, n_squared)) % (n_squared)
    theta = (a * m * beta) % n

    secret_key = beta * m
    public_key = (g, n, theta)
    field = n * m

    return secret_key, public_key, field
