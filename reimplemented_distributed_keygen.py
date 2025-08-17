from Crypto.Random import random
from Crypto.Util import number
import multiprocessing
from utilities import generate_prime
import math

class KeyGen:
    def __init__(self):
        self.N = 8
        self.T = 3
        self.reconstruction_subset = (2 * self.T) + 1
        self.K = 1024
        self.lower_bound = pow(2, self.K - 1)  # Upper and lower bounds just mean that the generated value is 1024 bits
        self.upper_bound = pow(2, self.K) - 1

    
    def parallel_process(self, info):
        pipes, party_number = info
        p = self.generate_secret(party_number)
        q = self.generate_secret(party_number)
        
        # Ignoring the primes of the functions for now as they are for verification
        f = self.create_polynomial(p)
        g = self.create_polynomial(q)
        h = self.create_polynomial(0, h_func=True)

        function_results = []
        for target in range(1, self.N + 1):
            p_result = self.simulate_polynomial(target, f)
            q_result = self.simulate_polynomial(target, g)
            h_result = self.simulate_polynomial(target, h)
            collected_result = (p_result, q_result, h_result)
            if target == party_number:
                function_results.append(collected_result)
                
            elif party_number < target:
                pipes[party_number, target][0].send(collected_result)
                received_result = pipes[party_number, target][0].recv()
                function_results.append(received_result)

            elif party_number > target:
                pipes[target, party_number][1].send(collected_result)
                received_result = pipes[target, party_number][1].recv()
                function_results.append(received_result)
        
        total_p = 0
        total_q = 0
        total_h = 0
        for result in function_results:
            total_p += result[0]
            total_q += result[1]
            total_h += result[2]
        
        party_n = ((total_p * total_q) + total_h) % self.p_dash
        p_q_sum = p + q
        
        return party_number, party_n, p_q_sum

    
    def simulate_polynomial(self, input_value, coefficients):
        result = 0
        for exponent, coeff in enumerate(coefficients):
            result += coeff * pow(input_value, exponent)
        result %= self.p_dash

        return result


    def create_polynomial(self, constant, h_func=False):
        if h_func:
            max_degree = (2 * self.T) + 1
        else:
            max_degree = self.T + 1
        
        coefficients = [constant]
        for exponent in range(max_degree):
            coeff = random.randint(0, self.p_dash - 1)
            coefficients.append(coeff)
        
        return tuple(coefficients)


    def generate_secret(self, party):
        random_value = random.randint(self.lower_bound, self.upper_bound) 
        if party == 1:
            while random_value % 4 != 3:
                random_value = random.randint(self.lower_bound, self.upper_bound) 
        else:
            while random_value % 4 != 0:
                random_value = random.randint(self.lower_bound, self.upper_bound) 
        
        return random_value

    
    def reconstruct_n(self, values):
        reconstructed_n = 0
        for j in range(self.reconstruction_subset):
            numerator = values[j][1]
            denominator = 1
            for m in range(self.reconstruction_subset):
                if m != j:
                    x_at_m = values[m][0]
                    x_at_j = values[j][0]
                    numerator *= x_at_m
                    denominator *= (x_at_m - x_at_j)
            reconstructed_n += numerator // denominator  # integer division is safe
        reconstructed_n %= self.p_dash
        
        return reconstructed_n

    def calculate_n(self):
        lowest_p_dash = pow(self.N * 3 * self.lower_bound, 2).bit_length()
        self.p_dash = generate_prime(lowest_p_dash + 1)
        with multiprocessing.Pool() as pool:
            pipes = {}
            for value in range(1, self.N + 1):
                for pairing_value in range(value + 1, self.N + 1):  # Generates duplex pipes between each process
                    conn_lower, conn_upper = multiprocessing.Pipe()
                    pipes[value, pairing_value] = conn_lower, conn_upper
            parameters = tuple((pipes, value) for value in range(1, self.N + 1))  # A bit redundant
            self.all_n = tuple(pool.map(self.parallel_process, parameters))
            
        generated_n = self.reconstruct_n(self.all_n)
        if generated_n % 2 == 0:
            print("Even number generated, retrying.")
            self.calculate_n()
        elif generated_n % 4 != 1:
            print("Number mod 4 is not 1, retrying.")
            self.calculate_n()

        if not self.check_n_primality(generated_n):
            print("Failed v product test, retrying.")
            self.calculate_n()

        #p_q_overall_sum = sum(i[2] for i in all_n)
        #totient_n = generated_n + 1 - p_q_overall_sum  # May need to divide by 4, this acts as m

        return generated_n
    
    def check_n_primality(self, n):
        g = random.randint(1, n - 1)
        jacobi_result = self.jacobi_symbol(g, n)
        while jacobi_result != 1:
            g = random.randint(1, n - 1)
            jacobi_result = self.jacobi_symbol(g, n)
        
        all_v = []
        for party in self.all_n:  # This part should really be calculated by the parties
            if party[0] == 1:
                exponent = (n - (party[2]) + 1) // 4
                v_1 = pow(g, exponent, n)
            else:
                exponent = party[2] // 4
                v = pow(g, exponent, n)  # Unclear if must be mod n
                all_v.append(v)
        if math.prod(all_v) % n == v_1 or math.prod(all_v) % n == -1 * v_1:  # Might manually do product later
            return True
        return False
        

            
    
    def jacobi_symbol(self, g, n, parity=1):  # Relies on odd n
        while g != 0:
            while g % 2 == 0:
                g //= 2
                n_mod_8 = n % 8
                if n_mod_8 in (3, 5):
                    parity *= -1
            g, n = n, g
            if g % 4 == 3 and n % 4 == 3:
                parity *= -1
            g %= n
        if n == 1:
            return parity
        else:
            return 0
        

        
        

    

if __name__ == "__main__":
    test = KeyGen()
    print(test.calculate_n())