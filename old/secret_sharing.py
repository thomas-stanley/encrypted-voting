from Crypto.Util import number
from Crypto.Random import random


PRIME_SIZE = 4096
finite_field_prime = number.getPrime(PRIME_SIZE)
print("Prime generated!")


# Constructing polynomial
SHARES = 100
RECONSTRUCTION_SUBSET = 50
with open("privatekey.txt", "r") as file:
    SECRET = int(file.readline().strip("\n"))  # Secret is 4095 bits
coefficients = []
for coefficient in range(RECONSTRUCTION_SUBSET - 1):
    random_coefficient = random.randint(1, finite_field_prime)  # I don't really know what the range should be for this coefficient
    coefficients.append(random_coefficient)
coefficients.insert(0, SECRET)
coefficients = tuple(coefficients)  # Security with immutability


shards = []
for x_ord in range(1, SHARES + 1):
    y_ord = 0
    for exponent, coefficient in enumerate(coefficients):
        y_ord += coefficient * pow(x_ord, exponent)
    y_ord %= finite_field_prime  # mod to prevent the vulnerability with using integer arithmetic
    shards.append((x_ord, y_ord))
shards = tuple(shards)  # Security with immutability

# For sake of working here, I'm just going to use the first k x_ords instead of randomly doing it (or randomly distributing shards)
# Lagrange interpolation
# Using the first k x_ords is actually probably the best idea, I can simplify my maths to prevent float issues and remain integer (I think)

reconstructed_secret = 0
for j in range(RECONSTRUCTION_SUBSET):
    numerator = shards[j][1]
    denominator = 1
    for m in range(RECONSTRUCTION_SUBSET):
        if m != j:
            x_at_m = shards[m][0]
            x_at_j = shards[j][0]
            numerator *= x_at_m
            denominator *= (x_at_m - x_at_j)
    reconstructed_secret += numerator // denominator  # I've done some calculations, this is safe to integer divide. There may be efficiences to be had here if I always use x_0 -> x_k
reconstructed_secret %= finite_field_prime
print(reconstructed_secret)
print(reconstructed_secret == SECRET)