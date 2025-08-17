from Crypto.Random import random
from utilities import generate_prime
from reimplemented_distributed_keygen import KeyGen

def generate_safe_keys():
    # Should probably do a bit length check to ensure gcd is safe for primes.
    p_safe, q_safe = generate_safe_prime(), generate_safe_prime() # Default prime length is 2048 bits
    p_germain, q_germain = (p_safe - 1) // 2, (q_safe - 1) // 2  # We already know it's safe so can do integer division

    n = p_safe * q_safe
    n_squared = n ** 2
    m = p_germain * q_germain

    beta, a, b = random.randint(1, n - 1), random.randint(1, n - 1), random.randint(1, n - 1)

    g = (pow(n + 1, a, n_squared) * pow(b, n, n_squared)) % (n_squared)
    theta = (a * m * beta) % n

    secret_key = beta * m
    public_key = (g, n, theta)
    field = n * m

    return secret_key, public_key, field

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


def partially_distributed_generate_keys():
    n, m = KeyGen().calculate_n()
    n_squared = n ** 2

    beta, a, b = random.randint(1, n - 1), random.randint(1, n - 1), random.randint(1, n - 1)

    g = (pow(n + 1, a, n_squared) * pow(b, n, n_squared)) % (n_squared)
    theta = (a * m * beta) % n

    secret_key = beta * m
    public_key = (g, n, theta)
    field = n * m

    return secret_key, public_key, field
