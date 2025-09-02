from Crypto.Random import random
from paillier_backend.utilities import generate_prime

def generate_keys(parties):  # This seems to work and is much faster.
    primes_to_check = find_primes_to_n(parties)
    p, q = generate_valid_prime(parties, primes_to_check), generate_valid_prime(parties, primes_to_check)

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

def generate_valid_prime(parties, primes_to_check):
    prime_num = generate_prime()
    while not valid_prime(prime_num, parties, primes_to_check):
        prime_num = generate_prime()
    return prime_num


def valid_prime(prime, parties, to_check):
    germain_value = (prime - 1) // 2
    for prime_num in to_check:
        if germain_value % prime_num == 0:
            return False
    return True

def find_primes_to_n(parties):
    primes = [3]  # Don't need to include 2 as the prime generation won't create an even number.
    for prime_candidate in range(5, parties, 2):
        prime = True
        for prime_num in primes:
            if prime_candidate % prime_num == 0:
                prime = False
                break
        if prime:
            primes.append(prime_candidate)
    return primes
