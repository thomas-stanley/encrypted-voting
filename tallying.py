from Crypto.Random import random
from Crypto.Util import number
import math
from time import time

PRIME_SIZE = 2048

prime_equal_length = False
while not prime_equal_length:
    prime_1, prime_2 = number.getPrime(PRIME_SIZE), number.getPrime(PRIME_SIZE)  # p and q, for now I use a library to get primes
    prime_equal_length = len(str(prime_1)) == len(str(prime_2))


prime_product = prime_1 * prime_2  # n
int_g = prime_product + 1  # g
lambda_totient = (prime_1 - 1) * (prime_2 - 1)  # lambda
mu_inverse_totient = pow(lambda_totient, -1, prime_product)  # mu

public_key = (prime_product, int_g)
private_key = (lambda_totient, mu_inverse_totient)

vote = 17

random_r = random.randint(1, (prime_product - 1)) # 0 < r < n, for now, no checks that gcd(r, n) != 1 as it is so unlikely
prime_product_squared = pow(prime_product, 2)
g_to_vote = pow(int_g, vote, prime_product_squared)
r_to_prime_product = pow(random_r, prime_product, prime_product_squared)
ciphertext = (g_to_vote * r_to_prime_product) % prime_product_squared
#print(ciphertext)

ciphertext_to_totient = pow(ciphertext, lambda_totient, prime_product_squared)
l_function = (ciphertext_to_totient - 1) // prime_product  # floor division to keep as integer - DO NOT CHANGE THIS TO NORMAL DIVISION
plaintext = (l_function * mu_inverse_totient) % prime_product
print(plaintext)