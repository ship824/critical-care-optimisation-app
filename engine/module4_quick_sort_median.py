"""
module4_quick_sort_median.py

The code implementts the quick sort Median3 strategy. It uses ideas and concepts from Practical 09 - Advanced sorting
"""
from my_functions import my_length, my_range

def quickSort_Median3(A):  #main driver function - the one which is called in the file which drives interactivity with user
    if my_length(A) > 1:
        quickSortRecurse_Median3(A, 0, my_length(A) - 1)

def quickSortRecurse_Median3(A, leftIndex, rightIndex): #function to sort elements before and after pivot(median value)
    if leftIndex < rightIndex:
        pivotIndex = doPartitioning_Median3(A, leftIndex, rightIndex)
        quickSortRecurse_Median3(A, leftIndex, pivotIndex - 1)
        quickSortRecurse_Median3(A, pivotIndex + 1, rightIndex)

def doPartitioning_Median3(A, leftIndex, rightIndex): #dividing elements about the median value
    midIndex = (leftIndex + rightIndex) // 2

    left = A[leftIndex]
    mid = A[midIndex]
    right = A[rightIndex]
    
    if (left <= mid <= right) or (right <= mid <= left):
        pivotIndex = midIndex
        pivot = mid

    elif (mid <= left <= right) or (right <= left <= mid):
        pivotIndex = leftIndex
        pivot = left

    else:
        pivotIndex = rightIndex
        pivot = right

    A[leftIndex], A[pivotIndex] = A[pivotIndex], A[leftIndex]

    p = A[leftIndex]  #p for pivot
    bottom = leftIndex + 1
    top = rightIndex

    while bottom <= top:
        while bottom <= top and A[top] >= p:
            top = top - 1

        while bottom <= top and A[bottom] <= p:
            bottom = bottom + 1

        if bottom <= top:
            A[bottom], A[top] = A[top], A[bottom] #swaps top and bottom values

    A[leftIndex], A[top] = A[top], A[leftIndex] #swaps element at leftIdx with that at the top
    return top
