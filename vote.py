from threshold_paillier import Paillier

paillier_cryptosystem = Paillier()
votes = (0, 1, 1, 0, 1, 0, 1)
ciphertext_product = 1
for value in votes:
    ciphertext = paillier_cryptosystem.encrypt_plaintext(value)  # Value should be integer
    ciphertext_product *= ciphertext

print(paillier_cryptosystem.decrypt_ciphertext(ciphertext_product))
