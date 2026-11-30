"""
test_module4_quick_sort.py

The file contains code to test the 3 quick sort strategies(left-pivot, Median of three and random)
"""
import module4_quick_sort_left
import module4_quick_sort_median
import module4_quick_sort_random

def main():
    # testing quick sort left pivot strategy
    array = [6, 8, 4, 1, 0, 11]
    print("### TESTING QUICK SORT LEFT PIVOT STRATEGY ###")
    print("Initial array: ", array)
    module4_quick_sort_left.quickSort(array)
    print("Resulting array: ", array)
    print("\n")
    
    #testing quick sort Median of Three strategy
    array = [6, 8, 4, 1, 0, 11]
    print("### TESTING QUICK SORT MEDIAN OF THREE STRATEGY ###")
    print("Initial array: ", array)
    module4_quick_sort_median.quickSort_Median3(array)
    print("Resulting array: ", array)
    print("\n")
    
    #testing quick sort Random strategy
    array = [6, 8, 4, 1, 0, 11]
    print("### TESTING QUICK SORT RANDOM STRATEGY ###")
    print("Initial array: ", array)
    module4_quick_sort_random.quickSort_Random(array)
    print("Resulting array: ", array)

if __name__ == "__main__":
    main()
