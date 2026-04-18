from time import time
from functools import wraps

def timer(func):
    @wraps(func)  # As a decorator, it 'wraps' around the function it is timing
    def wrapper(*args, **kwargs):
        # Check the time before and after the 'wrapped' function is run and find the difference to calculate time taken
        start = time()
        result = func(*args, **kwargs)
        end = time()
        time_taken = end - start
        print(f"{func.__name__} took {time_taken:.4f} seconds")
        return result
    return wrapper