"""
test_module4_merge_sort.py

The file contains code to test functions in module4_merge_sort.py(merge sort algorithm)
"""
from module4_merge_sort import mergesort

def main():
    array = [2, 3, 7, 10, 1, 4, 6, 0]
    print("Initial array: ", array)
    mergesort.mergeSort(array) #call the main driver function for merge sort
    print("Resulting array: ", array)

if __name__ == "__main__":
    main()
