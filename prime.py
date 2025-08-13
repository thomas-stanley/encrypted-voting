import subprocess
from Crypto.Util import number

def generate_safe_prime(bits=2048):
    prime = subprocess.run(
        ["openssl", "prime", "-generate", "-safe", "-bits", str(bits)],
        capture_output=True,
        encoding="utf-8",
        check=True
    )

    return int(prime.stdout.strip())

p = generate_safe_prime(2048)
print(p.bit_length())
print(number.isPrime(p))