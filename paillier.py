from Crypto.Random import random
from Crypto.Util import number

def initialise_keys(prime_size):
    prime_equal_length = False
    while not prime_equal_length:
        prime_1, prime_2 = number.getPrime(PRIME_SIZE), number.getPrime(PRIME_SIZE)  # p and q, for now I use a library to get primes
        prime_equal_length = prime_1.bit_length() == prime_2.bit_length()


    prime_product = prime_1 * prime_2  # n
    int_g = prime_product + 1  # g
    lambda_totient = (prime_1 - 1) * (prime_2 - 1)  # lambda
    mu_inverse_totient = pow(lambda_totient, -1, prime_product)  # mu

    public_key = (prime_product, int_g)
    private_key = (lambda_totient, mu_inverse_totient)
    return public_key, private_key

def calculate_ciphertext(plaintext, prime_product, int_g):
    # This r might need to be updated to be instead a random integer from Z*(N^2)
    random_r = random.randint(1, (prime_product - 1)) # 0 < r < n, for now, no checks that gcd(r, n) != 1 as it is so unlikely
    prime_product_squared = pow(prime_product, 2)
    g_to_vote = pow(int_g, plaintext, prime_product_squared)
    r_to_prime_product = pow(random_r, prime_product, prime_product_squared)
    ciphertext = (g_to_vote * r_to_prime_product) % prime_product_squared
    return ciphertext

def ciphertext_multiplication(prime_product, int_g, *args):
    product = 1
    for value in args:
        product *= value
    modulus_product = product % pow(prime_product, 2)
    return modulus_product

def calculate_plaintext(ciphertext, lambda_totient, mu_inverse_totient, prime_product, int_g):
    ciphertext_to_totient = pow(ciphertext, lambda_totient, pow(prime_product, 2))  # Could precalculate prime product squared from earlier
    l_function = (ciphertext_to_totient - 1) // prime_product  # Integer division to keep as integer - DO NOT CHANGE THIS TO NORMAL DIVISION
    plaintext = (l_function * mu_inverse_totient) % prime_product
    return plaintext

PRIME_SIZE = 2048

public_key, private_key = initialise_keys(PRIME_SIZE)
votes = (1, 0, 1, 0, 0, 0, 1)
ciphertexts = tuple(calculate_ciphertext(vote, *public_key) for vote in votes)
combined_ciphertext = ciphertext_multiplication(*public_key, *ciphertexts)
with open("ciphertext.txt", "w") as file:
    file.write(str(combined_ciphertext))
with open("privatekey.txt", "w") as file:
    file.write(f"{private_key[0]}\n{private_key[1]}")
plaintext_summation = calculate_plaintext(combined_ciphertext, *private_key, *public_key)
print(plaintext_summation)