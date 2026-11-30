"""
module4_quick_sort_left.py

The code implements the quick-sort left pivot strategy. It uses ideas and concepts from Practical 09 - Advanced Sorting
"""
from my_functions import my_range, my_length

def quickSort(A): #main driver function - the one which is called when interacting with user
    if my_length(A) > 1:
        quickSortRecurse(A, 0, my_length(A) - 1)

def quickSortRecurse(A, leftIndex, rightIndex): #sorting elements before and after pivot
    if leftIndex < rightIndex:
        pivotIndex = doPartitioning(A, leftIndex, rightIndex)
        quickSortRecurse(A, leftIndex, pivotIndex - 1) #recursive call
        quickSortRecurse(A, pivotIndex + 1, rightIndex) #recursive call

def doPartitioning(A, leftIndex, rightIndex): #dividing around the left element(pivot)
    p = A[leftIndex]  #p for pivot
    bottom = leftIndex + 1
    top = rightIndex

    while bottom <= top:
        while bottom <= top and A[top] >= p:
            top = top - 1

        while bottom <= top and A[bottom] <= p:
            bottom = bottom + 1

        if bottom <= top:
            A[bottom], A[top] = A[top], A[bottom] #swapping bottom and top element

    A[leftIndex], A[top] = A[top], A[leftIndex] #swapping element at leftIdx with that at top
    return top

