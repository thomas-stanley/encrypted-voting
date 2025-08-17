from Crypto.Random import random
from Crypto.Util import number
import multiprocessing
from utilities import generate_prime

def calculate_N(info, n=8, t=3, k=1024):  # All EXCEPT P_1, t < n/2 (as expected, by default n = 8, t = 3)
    pipes, party_num = info

    lower_bound = pow(2, k - 1)
    upper_bound = pow(2, k) - 1

    p_i, q_i = random_valid_secret(party_num, lower_bound, upper_bound), random_valid_secret(party_num, lower_bound, upper_bound)

    min_p_dash = pow(n * 3 * lower_bound, 2)
    p_dash = generate_prime(min_p_dash.bit_length() + 1)


    p_i_dash, q_i_dash = random.randint(0, p_dash - 1), random.randint(0, p_dash - 1)

    f_i = generate_polynomial(p_i, p_dash)
    f_i_dash = generate_polynomial(p_i_dash, p_dash)
    g_i = generate_polynomial(q_i, p_dash)
    g_i_dash = generate_polynomial(q_i_dash, p_dash)

    c_0_dash = random.randint(0, p_dash - 1)  # This may need to be 0, I'm not sure
    h_i = generate_polynomial(0, p_dash, True)
    h_i_dash = generate_polynomial(c_0_dash, p_dash, True)

    received_tuples = []
    for other_process in range(1, n + 1):  # Share verification to be added.
        p_i_j = calculate_function(other_process, f_i, p_dash)
        p_i_dash_j = calculate_function(other_process, f_i_dash, p_dash)
        q_i_j = calculate_function(other_process, g_i, p_dash)
        q_i_dash_j = calculate_function(other_process, g_i_dash, p_dash)
        h_i_j = calculate_function(other_process, h_i, p_dash)
        h_i_dash_j = calculate_function(other_process, h_i_dash, p_dash)
        to_send = (p_i_j, p_i_dash_j, q_i_j, q_i_dash_j, h_i_j, h_i_dash_j)

        if party_num < other_process:
            pipes[party_num, other_process][0].send(to_send)
            received_tuples.append(pipes[party_num, other_process][0].recv())
        elif party_num == other_process:
            received_tuples.append(to_send)  # I assume this is necessary
        else:
            pipes[other_process, party_num][1].send(to_send)
            received_tuples.append(pipes[other_process, party_num][1].recv())
    
    p_sum = 0
    q_sum = 0
    h_sum = 0
    for value_series in received_tuples:
        p_sum += value_series[0]
        q_sum += value_series[2]
        h_sum += value_series[4]
    N_i = ((p_sum * q_sum) + h_sum) % p_dash
    return party_num, N_i, p_dash
    

            


def calculate_function(input_value, function, p_dash):
    result = 0
    for exponent, coeff in enumerate(function):
        result += coeff * pow(input_value, exponent)
    result %= p_dash
    return result

def random_valid_secret(party_num, lower, upper):
    value = random.randint(lower, upper)
    if party_num == 1:
        while value % 4 != 3:
            value = random.randint(lower, upper)
    else:
        while value % 4 != 0:  # assuming k=1024
            value = random.randint(lower, upper)
    return value

def generate_polynomial(constant, p_dash, h_polynomial=False, t=3):
    coefficients = [constant]

    if h_polynomial:
        t *= 2

    for coeff in range(t):
        random_coeff = random.randint(0, p_dash - 1)
        coefficients.append(random_coeff)

    return tuple(coefficients)

PARTIES = 8
POLYNOMIAL_DEGREE = 3

with multiprocessing.Pool() as pool:
    pipes = {}
    calculation_values = tuple(party for party in range(1, PARTIES + 1))
    for value in calculation_values:
        for pairing_index in range(value, len(calculation_values)):  # Generates duplex pipes between each process
            pairing_value = calculation_values[pairing_index]
            lower, upper = multiprocessing.Pipe()
            pipes[value, pairing_value] = lower, upper
    
    parameters = tuple((pipes, value) for value in calculation_values)  # This needs to be fixed so only necessary pipes are distributed to each core
    n_dashes = tuple(pool.map(calculate_N, parameters))

    n = 0
    reconstruction_subset = (2 * POLYNOMIAL_DEGREE) + 1
    for j in range(reconstruction_subset):
        numerator = n_dashes[j][1]
        denominator = 1
        for m in range(reconstruction_subset):
            if m != j:
                x_at_m = n_dashes[m][0]
                x_at_j = n_dashes[j][0]
                numerator *= x_at_m
                denominator *= (x_at_m - x_at_j)
        n += numerator // denominator  # Integer divide safe
    print(n.bit_length())
    print(n_dashes[0][2].bit_length())
    #n %= n_dashes[0][2]
    
