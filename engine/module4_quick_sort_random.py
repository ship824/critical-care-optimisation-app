"""
module4_quick_sort_random.py

The code implements the quick sort random strategy. It implements ideas and concepts from Practical 09 - Advanced sorting
"""
import random
from my_functions import my_range, my_length

def quickSort_Random(A): #function for quick sort(choosing random element as pivot strategy) - main driver function
    if my_length(A) > 1:
        quickSortRecurse_Random(A, 0, my_length(A) - 1)

def quickSortRecurse_Random(A, leftIndex, rightIndex):  #sorting elements before and after a random pivot
    if leftIndex < rightIndex:
        pivotIndex = doPartitioning_Random(A, leftIndex, rightIndex)
        quickSortRecurse_Random(A, leftIndex, pivotIndex - 1) #recursive call
        quickSortRecurse_Random(A, pivotIndex + 1, rightIndex) #recursive call

def doPartitioning_Random(A, leftIndex, rightIndex): #dividing elements about the pivot

    pivotIndex = random.randint(leftIndex, rightIndex)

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
            A[bottom], A[top] = A[top], A[bottom]  #swaps top and bottom values

    A[leftIndex], A[top] = A[top], A[leftIndex] #swaps element as leftIdx with that at top
    return top
