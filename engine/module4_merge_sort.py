"""
module4_merge_sort.py

The file contains code to implement the merge sort algorithm on data. It includes ideas and concepts from Practical 09 -Advanced sorting
"""
from my_functions import my_length, my_range

class mergesort():
    def mergeSort(A):  #main driver function - the one which is callled in the test code and file for interactivity with user
        if my_length(A) > 1:
            mergesort.mergeSortRecurse(A, 0, my_length(A) - 1)

    def mergeSortRecurse(A, leftIndex, rightIndex):  #dividing the array and sort and merge it
        if leftIndex < rightIndex:
            midIndex = (leftIndex + rightIndex) // 2
            mergesort.mergeSortRecurse(A, leftIndex, midIndex)
            mergesort.mergeSortRecurse(A, midIndex + 1, rightIndex) #recursive call
            mergesort.merge(A, leftIndex, midIndex, rightIndex)

    def merge(A, leftIndex, midIndex, rightIndex):  #merging 2 sorted parts
        left = A[leftIndex:midIndex + 1].copy()
        right = A[midIndex + 1:rightIndex + 1].copy()

        x, y, pointer = 0, 0, leftIndex

        while x < my_length(left) and y < my_length(right):
            if left[x] <= right[y]:
                A[pointer] = left[x]
                x = x + 1
            else:
                A[pointer] = right[y]
                y = y + 1
            pointer = pointer + 1

        while x < my_length(left):
            A[pointer] = left[x]
            x = x + 1
            pointer = pointer + 1

        while y < my_length(right):
            A[pointer] = right[y]
            y = y + 1
            pointer = pointer + 1

