from Crypto.Random import random
from utilities import generate_safe_prime


def generate_keys():
    p_safe, q_safe = generate_safe_prime(), generate_safe_prime() # Default prime length is 2048 bits
    p_germain, q_germain = (p_safe - 1) // 2, (q_safe - 1) // 2  # We already know it's safe so can do integer division

    n = p_safe * q_safe
    n_squared = n ** 2
    m = p_germain * q_germain  # This most likely can instead be (p-1)(q-1)

    beta, a, b = random.randint(1, n - 1), random.randint(1, n - 1), random.randint(1, n - 1)

    g = (pow(n + 1, a, n_squared) * pow(b, n, n_squared)) % (n_squared)
    theta = (a * m * beta) % n

    secret_key = beta * m
    public_key = (g, n, theta)
    field = n * m

    return secret_key, public_key, field