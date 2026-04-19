import subprocess

def generate_prime(bits=2048):  # Runs a subprocess (essentially runs a command line prompt) that generates a large prime
    prime = subprocess.run(
        ["openssl", "prime", "-generate", "-bits", str(bits)],
        capture_output=True,
        encoding="utf-8",
        check=True
    )

    return int(prime.stdout.strip())