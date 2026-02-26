import sys
import math
import numpy as np
from scipy.optimize import linear_sum_assignment # source https://scipy.org/
# import pandas as pd
# from sklearn import ...

#customers: list[str] = []
#products: list[str] = []

# Case 1: if number of letters in product name is even, SS = count of vowels (a,e,i,o,u,y) in customer name * 1.5
# Case 2: if number of letters in product name is odd, SS = count of consonants !(a,e,i,o,u,y) in customer name
# Case 3: if number of letters in customer name and product name share any common factors, SS = letters in customer name * 1.5
# it is not clear if Case 1 and Case 2 are mutually exclusive of Case 3, does Case 3 take precedence over 1 and 2.
# It turns out case 3 is in addition to Case 1 or 2 
def calculate_customer_ss(customer_name:str,products:list) -> list:
  alphabet: set = {'a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z'}
  vowels: set = {'a','e','i','o','u','y'}
  consonants: set = alphabet - vowels
  #print(consonants)
  customer_product_scores: list[tuple(str,float)] = []
  case_1_score_multiplier = 1.5
  case_3_score_multiplier = 1.5
  
  # Count letters and vowels
  customer_letter_count: int = sum(1 for letter in customer_name.lower() if letter.isalpha())
  customer_vowel_count: int = sum(1 for letter in customer_name.lower() if letter.isalpha() and letter in vowels)
  customer_consonant_count: int = sum(1 for letter in customer_name.lower() if letter.isalpha() and letter in consonants)
  #print(customer_name, customer_letter_count, customer_vowel_count,customer_consonant_count)
  # Calculate each product score for this customer
  for product_name in products:
    product_letter_count: int = sum(1 for letter in product_name.lower() if letter.isalpha())
    	
    # Even, Case 1
    if (product_letter_count % 2 == 0):
      #print(1)
      ss = customer_vowel_count * case_1_score_multiplier
      #customer_product_scores.append((product_name,customer_vowel_count * case_1_score_multiplier))
    # Odd, Case 2
    # (product_letter_count % 2 != 0)
    else:
      #print(2)
      ss = customer_consonant_count
      #customer_product_scores.append((product_name,customer_consonant_count))
    
    # Common Factors, Case 3
    # using math module to find greatest common factor
    if (math.gcd(customer_letter_count,product_letter_count) > 1):
      #print(3)
      ss = ss * case_3_score_multiplier
      #customer_product_scores.append((product_name,customer_letter_count * case_3_score_multiplier))
  
    customer_product_scores.append((product_name,ss))
  #print(customer_product_scores)
  return customer_product_scores
  

def calculate_total_ss(customers: list[str], products: list[str]) -> float:
  all_scores: dict[str,list] = {}
  
  for customer in customers:
    all_scores[customer] = calculate_customer_ss(customer,products)
  
  # Find max product scores for each product,One product per customer
  # Create a matrix of size customers x products
  # Use np for matrix calculations, populate the matrix
  scores = np.zeros((len(customers), len(products)))
  for i, customer in enumerate(customers):
    for product_name, score in all_scores[customer]:
      j = products.index(product_name)
      scores[i, j] = score
  #print(scores)
  
  # Find max weights, each products_index value contains the product weighted most for the corresponding customer
  # Using scipy because it is optimized for these calculations, otherwise I would have several nested loops
  customers_index, products_index = linear_sum_assignment(scores, maximize=True) 
  #print(customers_index,products_index)
  
  # Assign scores to customers, sum the max_score
  customer_scores: dict[str,tuple(str,float)] = {}
  max_score: int = 0
  for c_i,p_i in zip(customers_index, products_index):
    score = scores[c_i,p_i]
    customer_scores[customers[c_i]] = (products[p_i],score)
    max_score += score
  
  #print(customer_scores)
  return max_score
  #print(f"{max_score:.2f}")

# Expects each line in the following format, comma separated customers;comma separated products:
# Customer 1, Customer 2, Customer 3;Product 1, Product 2....
for line in sys.stdin:
  # if no input return 0
  if (line.strip() == ""): print(0)
  
  temp_c, temp_p = line.strip().split(';')
  # If no customers or no products
  if (len(temp_c) == 0 or len(temp_p) == 0): print(0)
  
  customers: list[str] = temp_c.split(',')
  products: list[str] = temp_p.split(',')
  
  max_score = calculate_total_ss(customers, products)
  print(f"{max_score:.2f}")