"""
test_module2_HashTable.py - test code for module2_HashTable.py

The file contains code to test insert, delete, search and display methods implemented in module2_HashTable.py. It also involves the calculation of time taken to search for a patient ID, thus drawing focus on the efficiency of Hash Table for patient lookup.
"""

from module2_Patient import patient
from module2_HashTable import HashTable
import time

def main():
    table = HashTable()
    
    #list of patient details
    patients = [
            patient(1, "Tom", 65, "ICU",  1, "Critical"),
            patient(2, "Baikey", 66, "outpatient", 2, "inactive"),
            patient(3, "Sony", 67, "Ward 3", 3, "Admitted"),
            patient(4, "Sunny", 68, "Ward 4", 4, "Admitted"),
            patient(5, "Lisa", 69, "Ward 5", 5, "Critical"),
            patient(6, "Lee", 20, "ICU", 1, "Critical"),
            patient(7, "Mickey", 21, "Ward 7", 2, "Admitted"),
            patient(8, "Mouse", 22, "Ward 8", 3, "Admitted"),
            patient(9, "Daisy", 23, "Ward 9", 4, "Admitted"),
            patient(10, "Montana", 24, "Ward 10", 5, "Admitted"),
            patient(11, "Henry", 25, "ICU", 1, "Critical"),
            patient(12, "Shipra", 26, "Ward 12", 2, "Admitted"),
            patient(13, "Sawyer", 27, "Ward 13", 3, "Admitted"),
            patient(14, "Hai", 28, "Ward 14", 4, "Admitted"),
            patient(15, "Alyssa", 29, "Ward 15", 5, "Admitted"),
            patient(16, "Misie", 30, "ICU", 1, "Critical"),
            patient(17, "Sonia", 31, "Ward 17", 2, "Admitted"),
            patient(18, "Sazia", 32, "Ward 18", 3, "Admitted"),
            patient(19, "Ampersand", 33, "Ward 19", 4, "Admitted"),
            patient(20, "John", 34, "outpatient", 5, "inactive")

            ]
    #testing insert function
    for x in patients:
        table.insert(x)
    
    #testing collision
    collision = patient(47, "Collision", 50, "Ward 10", 3, "Admitted")
    table.insert(collision)

    #testing displayHashTable function
    table.displayHashTable()

    #testing search function on valid IDs
    print("**** TESTING search function on valid IDs ****")
    print("Searching for ID 15....")
    table.search(15)
    print("\nSearching for ID 7...")
    table.search(7)
    print("\nSearching for ID 4")
    table.search(4)

    #calculating time taken for 2 searches
    print("\nSearching for ID 10")
    start_time = time.time()
    table.search(10)
    end_time = time.time()
    time_taken = end_time - start_time
    print(f"Time taken to search for ID at index 10 is: {time_taken}s\n")

    print("Searching for ID 20")
    start_time = time.time()
    table.search(20)
    end_time = time.time()
    time_taken = end_time - start_time
    print(f"Time taken to search for ID at index 20 is: {time_taken}s\n")

    #testing search function on an inexistent ID
    print("**** TESTING search function on invalid ID ****")
    table.search(100)
    
    #testing delete function on a valid ID
    print("**** TESTING delete function on valid ID ****")
    table.delete(5)

    #demonstrate effect of searching an ID which has been deleted
    print("**** searching for an ID which as already been deleted ****")
    table.search(5)

    #testing delete function on an invalid ID
    print("**** TESTING delete function on invalid ID ****")
    table.delete(100)
    
    #display hashtable after delete operations
    table.displayHashTable()

if __name__ == "__main__":
    main()
