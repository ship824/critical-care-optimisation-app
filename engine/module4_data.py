"""
module4_data.py

The file contains functions for interact_with_module4.py.
"""
from my_functions import my_range, my_length, my_sort
from module4_merge_sort import mergesort
from module4_quick_sort_median import quickSort_Median3
from module4_quick_sort_random import quickSort_Random
from module4_quick_sort_left import quickSort
import random
import time

def list_data(seed, sizes = None): #function to determine data generated using a seed value of the user's choice
    random.seed(seed)
    #FIX: "sizes" added so the UI can offer other data sizes. Omitting it keeps the original [100, 500, 1000].
    s = sizes if sizes else [100, 500, 1000]
    data = {}

    for x in s:  #x refers to each item in list s
        random_numbers = [random.randint(1, 100) for _ in my_range(x)]
        print(f"\n### Listing data of size {x}, seed {seed} ###\n")
        print(random_numbers)
        
        nearly_sorted = random_numbers.copy()
        my_sort(nearly_sorted) #fully sorted data produced through complete sorting of random data 

        swap = int(x * 0.1)
        for _ in my_range(swap):
            i = random.randint(0, x - 1)
            j = random.randint(0, x - 1) 
            nearly_sorted[i], nearly_sorted[j] = nearly_sorted[j], nearly_sorted[i] #exchanging small number of elements within fully sorted data so that data becomes nearly sorted

        #FIX: the two blocks below were indented inside the swap loop, so the reversed copy and the
        #     dictionary entry were rebuilt once per swap (x*0.1 times) instead of once per size.
        #     The final values were correct but it wasted ~100k list operations at size 1000.
        #     The inner counter was also named "i", shadowing the swap index.
        reverse = [] #empty list to store data in descending order
        for k in my_range(my_length(nearly_sorted) - 1, -1, -1):
            reverse.append(nearly_sorted[k])

        #dictionary for easy access to 3 differently-ordered data
        data[x] = {
                "random data": random_numbers,
                "nearly sorted data": nearly_sorted,
                "data in descending order": reverse,
                }

    return data

def analyse(sort_function, my_data):  #function to determine and display durations of the sorting processes in a structured way

    print(f"\n### {sort_function.__name__} ### \n")
    print(f"{'Data size':<20}{'Data order':<40}{'Time taken/s':<60}")
    print("-" * 70)

    for size, conditions in my_data.items():
        for order, data in conditions.items():
            array = data.copy()
            start_time = time.perf_counter() #more advanced than time.time() - more accurate to determine time taken for sorting data
            sort_function(array)
            end_time = time.perf_counter()
            time_taken = end_time - start_time
            print(f"{size:<20}{order:<40}{time_taken:<60.6f}")
    print("-" * 70)




