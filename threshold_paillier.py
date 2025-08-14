from Crypto.Random import random
import math
import multiprocessing
from keygen import generate_keys
from decorators import timer

class Paillier:
    
    def __init__(self):
        self.secret_key, self.public_key, self.field = generate_keys()
        self.g, self.n, self.theta = self.public_key
        self.n_squared = self.n ** 2

    def encrypt_plaintext(self, M):  # M should be integer
        x = random.randint(1, self.n - 1)
        ciphertext = (pow(self.g, M, self.n_squared) * pow(x, self.n, self.n_squared)) % self.n_squared
        return ciphertext
    
    def decrypt_ciphertext(self, ciphertext):
        self.ciphertext = ciphertext
        self.initialise_polynomial()
        self.create_shards()
        self.parallel_decrypt()
        self.merge_decryption_shares()
        return self.deciphered_plaintext
    
    def initialise_polynomial(self):
        self.SHARES = 8
        self.RECONSTRUCTION_SUBSET = 4
        coefficients = [self.secret_key]
        
        for coeff in range(self.RECONSTRUCTION_SUBSET - 1):
            random_coeff = random.randint(0, self.field - 1)  # Including 0 is almost certainly safe
            coefficients.append(random_coeff)
        
        self.coefficients = tuple(coefficients)  # Immutable
    
    def create_shards(self):
        shards = []
        for x_ord in range(1, self.SHARES + 1):  # MUST START FROM 1 OTHERWISE SECRET WILL BE LEAKED.
            y_ord = 0
            for exponent, coeff in enumerate(self.coefficients):
                y_ord += coeff * pow(x_ord, exponent)
            y_ord %= self.field  # Mod to prevent vulnerability caused by integer arithmetic
            shards.append((x_ord, y_ord))

        self.shards = tuple(shards)  # Immutable

    def parallel_decrypt(self):
        with multiprocessing.Pool() as pool:
            decryption_shares = pool.map(self.parallel_partial_decrypt, self.shards)

        self.decryption_shares = tuple(decryption_shares)
    
    def parallel_partial_decrypt(self, party):
        exponent = 2 * party[1] * math.factorial(self.SHARES)
        partial_decryption = pow(self.ciphertext, exponent, self.n_squared)
        return (party[0], partial_decryption)

    """
    def partial_decrypt(self, ciphertext):  # This can be changed for performance to only decrypt with the required subset.
        decryption_shares = []
        for party in self.shards:
            exponent = 2 * party[1] * math.factorial(self.SHARES)  # 2 * s_i * Delta
            partial_decryption = pow(ciphertext, exponent, self.n_squared)
            # A verification can be done, I'll implement that later
            decryption_shares.append((party[0], partial_decryption))
        
        self.decryption_shares = tuple(decryption_shares)
    """
    def merge_decryption_shares(self):
        partial_plaintext_product = 1
        for party_index in range(self.RECONSTRUCTION_SUBSET):  # I have to reassign j later to make it easier for indexing the partial plaintext
            j, partial_plaintext = self.decryption_shares[party_index][0], self.decryption_shares[party_index][1]
            numerator, denominator = 1, 1
            for j_dash in range(1, self.RECONSTRUCTION_SUBSET + 1):  # This can be used as is as I don't need to index the decryption_shares
                if j != j_dash:  # Skip if they are equal or there will be a division by zero
                    numerator *= j_dash
                    denominator *= (j_dash - j)
            product_j_dash = numerator // denominator # Safe to do integer division here after collecting numerators and denominators
            exponent = 2 * math.factorial(self.SHARES) * product_j_dash
            to_multiply = pow(partial_plaintext, exponent, self.n_squared)

            partial_plaintext_product *= to_multiply
        partial_plaintext_product %= self.n_squared

        plaintexts_through_l = (partial_plaintext_product - 1) // self.n  # Should be okay for integer division

        self.deciphered_plaintext = ((plaintexts_through_l % self.n) * pow(4 * self.theta * (math.factorial(self.SHARES) ** 2), -1, self.n)) % self.n
