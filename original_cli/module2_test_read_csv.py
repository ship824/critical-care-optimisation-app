"""
module2_test_read_csv.py

This file tests code found in module2_read_csv.py. It reads in the csv file, patients.csv, inserts a new patient and saves the new output into a new file, module2_output.csv.
It includes ideas and concepts from Practical 07-Hash Table
"""

from module2_read_csv import read_csv, save_csv
from module2_HashTable import HashTable
from module2_Patient import patient

def main():
    table = read_csv("patients.csv")

    #testing search function on data in csv file
    print("Searching for ID 5: ", table.search(5))

    #testing insert function on data in csv file
    print("Inserting ID 21 into hash table...")
    table.insert(patient(21, "Alice", 13, "Ward 11", 1, "Admitted"))

    #testing delete function on data in csv file
    print("Deleting ID 3...")
    table.delete(3)

    #save changes in another file
    save_csv(table, "output.csv")
    print("Changes saved to output.csv")


if __name__ == "__main__":
    main()
