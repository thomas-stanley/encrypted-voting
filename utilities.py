import subprocess

def generate_safe_prime(bits=2048):
    prime = subprocess.run(
        ["openssl", "prime", "-generate", "-safe", "-bits", str(bits)],
        capture_output=True,
        encoding="utf-8",
        check=True
    )

    return int(prime.stdout.strip())

def generate_prime(bits=2048):
    prime = subprocess.run(
        ["openssl", "prime", "-generate", "-bits", str(bits)],
        capture_output=True,
        encoding="utf-8",
        check=True
    )

    return int(prime.stdout.strip())