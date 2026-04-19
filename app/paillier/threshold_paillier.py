from Crypto.Random import random
from math import factorial
import multiprocessing
from app.paillier.keygen import generate_keys

class Paillier:
    
    def __init__(self):  # Initialises the characteristics of the threshold decryption as well as the encryption keys
        self.SHARES = 8  # > 3
        self.RECONSTRUCTION_SUBSET = 4  # >= shares / 2
        self.delta = factorial(self.SHARES)

        self.__secret_key, public_key, self.field = generate_keys(self.SHARES)
        self.g, self.n, self.theta = public_key
        self.n_squared = self.n ** 2

    def encrypt_plaintext(self, M: int):  # Encrypts a given plaintext
        x = random.randint(1, self.n - 1)
        ciphertext = (pow(self.g, M, self.n_squared) * pow(x, self.n, self.n_squared)) % self.n_squared
        return ciphertext
    
    def decrypt_ciphertext(self, ciphertext):  # Decryption follows the four stages below
        self.ciphertext = ciphertext
        self._initialise_polynomial()  # The polynomial is generated
        self._create_shards()  # Shards of the polynomial are generated
        self._parallel_decrypt()  # Decryption shares are calculated for each shard
        self._merge_decryption_shares()  # The decryption shares are merged to achieve a full decryption
        return self.deciphered_plaintext
    
    def _initialise_polynomial(self):  # A polynomial is generated with random coefficients and the secret key as the constant term
        coefficients = [self.__secret_key]
        
        for coeff in range(self.RECONSTRUCTION_SUBSET - 1):
            random_coeff = random.randint(1, self.field - 1)
            coefficients.append(random_coeff)
        
        self.coefficients = tuple(coefficients)
    
    def _create_shards(self):  # Shards are created for the polynomial for x=1,2,3... up to the number of shares
        shards = []
        for x_ord in range(1, self.SHARES + 1):
            y_ord = 0
            for exponent, coeff in enumerate(self.coefficients):
                y_ord += coeff * pow(x_ord, exponent)
            y_ord %= self.field  # Mod to prevent vulnerability caused by integer arithmetic
            shards.append((x_ord, y_ord))

        self.shards = tuple(shards)

    def _parallel_decrypt(self):  # Each shard is distributed to a thread and a decryption share is calculated for it in parallel
        with multiprocessing.Pool() as pool:
            decryption_shares = pool.map(self._parallel_partial_decrypt, self.shards)

        self.decryption_shares = tuple(decryption_shares)
    
    def _parallel_partial_decrypt(self, party):  # The partial decryption for a given shard is calculated
        exponent = 2 * party[1] * self.delta
        partial_decryption = pow(self.ciphertext, exponent, self.n_squared)
        return (party[0], partial_decryption)

    def _merge_decryption_shares(self):  # A form of Lagrange interpolation is used to reconstruct the polynomial given a subset of partial decryptions
        partial_plaintext_product = 1
        for party_index in range(self.RECONSTRUCTION_SUBSET):
            j, partial_plaintext = self.decryption_shares[party_index][0], self.decryption_shares[party_index][1]
            numerator, denominator = 1, 1
            for j_dash in range(1, self.RECONSTRUCTION_SUBSET + 1):
                if j != j_dash:  # Skip if they are equal or there will be a division by zero
                    numerator *= j_dash
                    denominator *= (j_dash - j)
            assert (numerator / denominator) == (numerator // denominator)  # Numerator and denominator is collected before dividing to prevent switching to floats as they do not support large enough numbers
            product_j_dash = numerator // denominator
            exponent = 2 * self.delta * product_j_dash
            to_multiply = pow(partial_plaintext, exponent, self.n_squared)

            partial_plaintext_product *= to_multiply
        partial_plaintext_product %= self.n_squared

        plaintexts_through_l = (partial_plaintext_product - 1) // self.n

        self.deciphered_plaintext = ((plaintexts_through_l % self.n) * pow(4 * self.theta * (self.delta ** 2), -1, self.n)) % self.n  # Stores the final decrypted plaintext
