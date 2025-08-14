from time import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time()
        result = func(*args, **kwargs)
        end = time()
        time_taken = end - start
        print(f"{func.__name__} took {time_taken:.4f} seconds")
        return result
    return wrapper