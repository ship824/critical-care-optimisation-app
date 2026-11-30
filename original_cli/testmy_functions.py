"""
testmy_functions.py - testing functions implemented in my_functions.py
"""

from my_functions import my_length, my_range, my_remove, my_pop, my_insert, my_enumerate, my_sort, my_isdigit

def main():

    #testing my_length function
    print("\n### TESTING my_length function ###")
    numbers = [1, 2, 3, 4, 5, 6]
    print("numbers: ", numbers)
    print("length of numbers: ", my_length(numbers))

    fruits = ["apple", "banana"]
    print("fruits: ", fruits)
    print("length of fruits: ", my_length(fruits))

    #testing my_range function
    print("\n### TESTING my_range function ###")
    print("Range(5): ", my_range(5))
    print("Range(3, 5): ", my_range(3, 5))
    print("Range(2, 10, 2): ", my_range(2 , 10, 2))
    print("Range(10, 2, -2): ", my_range(10, 2, -2))

    #testing my_remove function
    print("\n### TESTING my_remove function ###")
    listme = [1, 2, 3, 4]
    print(listme)
    listme = my_remove(listme, 2)
    print("Removing 2...")
    print(listme)

    #testing my_pop function
    print("\n### TESTING my_pop function ###")
    listme = [1, 2, 3, 4]
    print(listme)
    item, listme = my_pop(listme)
    print("Popping item: ", item)
    print(listme)

    #testing my_insert function
    print("\n### TESTING my_insert function ###")
    listme = [1, 2, 3, 4]
    print(listme)
    listme = my_insert(listme, 0, 1)
    print("inserting 1 at index 0...")
    print(listme)

    #testing my_enumerate function
    print("\n### TESTING my_enumerate function ###")
    listme = ["a", "b", "c", "d"]
    for i, letter in my_enumerate(listme):
        print(f"Index: {i}, value: {letter}")

    #testing my_sort function
    print("\n### TESTING my_sort function ###")
    listme = [1, 4, 3, 7, 0]
    print("Initial array: ", listme)
    my_sort(listme)
    print("Resulting array: ", listme)

    #testing my_isdigit function
    print("\n### TESTING my_isdigit function ###")
    print("my is_digit('456'): ", my_isdigit("456"))
    print("my_isdigit('shipra'): ", my_isdigit("shipra"))

if __name__ == "__main__":
    main()
