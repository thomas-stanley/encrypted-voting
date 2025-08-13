from Crypto.Random import random
import math


with open("safe_prime.txt", "r") as file:
    P_SAFE = int(file.readline().strip("\n"))
    Q_SAFE = int(file.readline().strip("\n"))

PRIME_PRODUCT = P_SAFE * Q_SAFE

P_GERMAIN = (P_SAFE - 1) // 2  # We already know it's safe so can do integer division
Q_GERMAIN = (Q_SAFE - 1) // 2

M_PRODUCT = P_GERMAIN * Q_GERMAIN

BETA_RANDOM = random.randint(1, PRIME_PRODUCT - 1)

A_RANDOM, B_RANDOM = random.randint(1, PRIME_PRODUCT - 1), random.randint(1, PRIME_PRODUCT - 1)


G_VALUE = (pow(1 + PRIME_PRODUCT, A_RANDOM, PRIME_PRODUCT ** 2) * pow(B_RANDOM, PRIME_PRODUCT, PRIME_PRODUCT ** 2)) % (PRIME_PRODUCT ** 2)

SECRET_KEY = BETA_RANDOM * M_PRODUCT


THETA = (A_RANDOM * M_PRODUCT * BETA_RANDOM) % PRIME_PRODUCT
PUBLIC_KEY = (G_VALUE, PRIME_PRODUCT, THETA)

def encrypt_plaintext(M, g, N, theta):
    x = random.randint(1, N - 1)
    CIPHERTEXT = (pow(g, M, N ** 2) * pow(x, N, N ** 2)) % N ** 2
    return CIPHERTEXT

votes = (0, 1, 1, 0, 1)
ciphertext_product = 1
for value in votes:
    CIPHERTEXT = encrypt_plaintext(value, *PUBLIC_KEY)
    ciphertext_product *= CIPHERTEXT

# ----

# Constructing polynomial
FIELD = PRIME_PRODUCT * M_PRODUCT
SHARES = 6
RECONSTRUCTION_SUBSET = 3

coefficients = [SECRET_KEY]
for coefficient in range(RECONSTRUCTION_SUBSET - 1):
    random_coefficient = random.randint(0, FIELD - 1)  # Including 0 is almost certainly safe
    coefficients.append(random_coefficient)

coefficients = tuple(coefficients)  # Immutable

# Getting polynomial function result

shards = []
for x_ord in range(1, SHARES + 1):  # MUST START FROM 1 OTHERWISE SECRET WILL BE LEAKED.
    y_ord = 0
    for exponent, coefficient in enumerate(coefficients):
        y_ord += coefficient * pow(x_ord, exponent)
    y_ord %= FIELD  # mod to prevent the vulnerability with using integer arithmetic
    shards.append((x_ord, y_ord))
shards = tuple(shards)  # Immutable

# Calculating partial decryptions
decryption_shares = []
for player in shards:
    exponent = 2 * player[1] * math.factorial(SHARES)  # 2 * s_i * Delta
    partial_decryption = pow(ciphertext_product, exponent, PRIME_PRODUCT ** 2)
    # A verification can be done but I'll implement that later
    decryption_shares.append((player[0], partial_decryption))
decryption_shares = tuple(decryption_shares)  # Immutable

# Collecting decryption shares to retrieve plaintext

product_of_partial_plaintexts = 1
for player_index in range(RECONSTRUCTION_SUBSET):  # I have to reassign j later to make it easier for indexing the partial plaintext
    j, partial_plaintext = decryption_shares[player_index][0], decryption_shares[player_index][1]
    numerator, denominator = 1, 1
    for j_dash in range(1, RECONSTRUCTION_SUBSET + 1):  # This can just be used as is as I don't need to index the decryption_shares
        if j != j_dash:  # Skip if they are equal
            numerator *= j_dash
            denominator *= (j_dash - j)
    product_j_dash = numerator // denominator  # Safe to do integer division here after collecting numerators and denominators
    exponent = 2 * math.factorial(SHARES) * product_j_dash
    to_multiply = pow(partial_plaintext, exponent, PRIME_PRODUCT ** 2)

    product_of_partial_plaintexts *= to_multiply
product_of_partial_plaintexts %= (PRIME_PRODUCT ** 2)

plaintexts_through_l = (product_of_partial_plaintexts - 1) // PRIME_PRODUCT  # Should be okay for integer division

deciphered_plaintext = ((plaintexts_through_l % PRIME_PRODUCT) * pow(4 * THETA * (math.factorial(SHARES) ** 2), -1, PRIME_PRODUCT)) % PRIME_PRODUCT

print(deciphered_plaintext)     
