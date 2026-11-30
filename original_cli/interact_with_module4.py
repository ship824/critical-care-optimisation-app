"""
interact_with_module4.py

The file contains code to allow the user to input command-line arguments and decide which type of sorting algorithm, strategy and seed they want to use. The same seed ensures that the same random numbers are generated each time the program is run.
"""

import module4_data
import sys
import time
from module4_merge_sort import mergesort
import module4_quick_sort_left
import module4_quick_sort_median
import module4_quick_sort_random
from my_functions import my_length

def merge_sort_function(A):
    mergesort.mergeSort(A) #calling function for mergesort

def quick_sort_left_function(A):
    module4_quick_sort_left.quickSort(A) #calling function for quick sort-left piot strategy

def quick_sort_median_function(A):
    module4_quick_sort_median.quickSort_Median3(A) #calling function for quick sort-median of 3 pivot strategy

def quick_sort_random_function(A):
    module4_quick_sort_random.quickSort_Random(A) #calling function for quick sort-random pivot strategy

def main():
    if my_length(sys.argv) < 3:  #handling error if user enters only the script name or only one argument
        print("\nUSAGE: python test_module4_data.py <sorting algorithm> <seed> where sorting algorithm is either 'm'(merge sort) OR 'q'(quick sort-left pivot strategy) OR 'x'(quick sort-median of 3 pivot strategy) OR 'y'(quick sort-random pivot strategy)")
        sys.exit(1) #exits the program cleanly

    algorithm = sys.argv[1].lower() #handling both lower and upper case letters for sorting algorithm
    seed = int(sys.argv[2])

    data = module4_data.list_data(seed)

    if algorithm == "m":
        module4_data.analyse(merge_sort_function, data)
    elif algorithm == "q":
        module4_data.analyse(quick_sort_left_function, data)
    elif algorithm == "x":
        module4_data.analyse(quick_sort_median_function, data)
    elif algorithm == "y":
        module4_data.analyse(quick_sort_random_function, data)
    else:
        print("\nSorting algorithm not found. Use 'm' OR 'q' OR 'x' OR 'y'.") #handling error if user enters any other letter in the arg[1] space
        sys.exit(1) #exits the program cleanly


if __name__ == "__main__":
    main()
