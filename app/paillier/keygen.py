from Crypto.Random import random
from app.paillier.utilities import generate_prime

def generate_keys(parties):  # Generates the public and private keys
    primes_to_check = find_primes_to_n(parties)
    p, q = generate_valid_prime(parties, primes_to_check), generate_valid_prime(parties, primes_to_check)  # Generates the two large primes

    n = p * q
    n_squared = n ** 2
    m = (p - 1) * (q - 1)

    beta, a, b = random.randint(1, n - 1), random.randint(1, n - 1), random.randint(1, n - 1)

    g = (pow(n + 1, a, n_squared) * pow(b, n, n_squared)) % (n_squared)
    theta = (a * m * beta) % n


    secret_key = beta * m
    public_key = (g, n, theta)
    field = n * m  # The field over which all calculations will be done (all numbers are taken to the modulus of this number)

    return secret_key, public_key, field

def generate_valid_prime(parties, primes_to_check):  # Generating primes until a valid one is generated
    prime_num = generate_prime()
    while not valid_prime(prime_num, parties, primes_to_check):
        prime_num = generate_prime()
    return prime_num


def valid_prime(prime, parties, to_check):  # Ensure that the the germain value found with the generated prime is not a multiple of any prime under the number of shares.
    germain_value = (prime - 1) // 2
    for prime_num in to_check:
        if germain_value % prime_num == 0:
            return False
    return True  # Were a prime with invalid germain value to be used, this could be exploited by a malicious party

def find_primes_to_n(parties):  # Finds all prime numbers up to the number of parties. This is important as the germain value of generated primes cannot be multiples of any of these numbers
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
