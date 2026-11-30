"""
my_functions.py - This file contains my own functions as substitutes for built-in functions
"""

def my_remove(first, element): #own function for built-in remove()
    result = []
    removed = False
    for i in first:
        if i == element and not removed:
            removed = True

        else:
            result.append(i)
    return result

def my_length(data): #own function for built-in len()
    count = 0
    for _ in data:
        count = count + 1
    return count

def my_range(start, stop = None, step = 1): #own function for built-in range()
    if stop == None:
        stop = start
        start = 0

    if step == 0:
        raise ValueError("step cannot be 0") #handles error when step is 0
    result = []
    if step > 0:
        while start < stop:
            result.append(start)
            start = start + step
    else:
        while start > stop:
            result.append(start)
            start = start + step
    return result

def my_pop(item): #own function for built-in pop()
    if my_length(item) == 0:
        return None, item

    last_item = item[my_length(item) - 1]

    listme = []
    for i in my_range(my_length(item) - 1):
        listme.append(item[i])

    return last_item, listme

def my_insert(item, index, value): #own function for built-in insert()
    listme = []

    for i in my_range(index):
        listme.append(item[i])

    listme.append(value)

    for i in my_range(index, my_length(item)):
        listme.append(item[i])
    return listme

def my_enumerate(iterate): #own function for built-in enumerate()
    i = 0
    for item in iterate:
        yield i, item #yield is a python keyword, not a built-in function
        i = i + 1

def my_sort(a):   #own function for sort() - arranges elements in ascending order
    x = my_length(a)
    for i in my_range(x - 1):
        for j in my_range(0, x - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a

def my_isdigit(x):  #ow function for isdigit() - verifies whether an element is a number or not
    if x == "":
        return False
    else:
        for token in x:
            if token > "9" or token < "0":
                return False
        return True

