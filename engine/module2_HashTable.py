"""
module2_HashTable.py - Hash-Based patient lookup

This module enables fast access to patient records in emergencies. It uses a hash table to store and retrieve patient data efficiently, without significant performance degradation.
"""
from module2_Patient import patient
from my_functions import my_range, my_enumerate

class HashTable():
    def __init__(self, size = 10):  #determining attributes for HashTable
        self.size = size
        self.table = [[] for _ in my_range(size)]
        self.count = 0

    def hash_func(self, key): #simple modulo-based hash function(ensures hash value stays within table size)
        return key % self.size

    def insert(self, patient):  #method to insert patient details into hash table
        i = self.hash_func(patient.PatientID)
        chain = self.table[i]

        for x in chain:
            if x.PatientID == patient.PatientID:
                print(f"Duplicate ID {patient.PatientID} found. Cannot insert patient") #raise error if another patient has the same ID as the one which the user is trying to insert
                return
        chain.append(patient)
        self.count = self.count + 1
        print(f"Inserting...\n{patient.display()} at index {i}\n")

        if self.count / self.size > 0.6:  #print a message when load factor exceeds threshold due to too many insertions
            print("-------------------------------------------------------------------------------------------------------------------------------------------------------------")
            print("Load factor has exceeded threshold(0.6). Resizing table...")
            print("-------------------------------------------------------------------------------------------------------------------------------------------------------------\n")
            self.resize()

    def resize(self):  #method to resize table when the number of insertions exceeds the threshold
        previous = self.table
        self.size = self.size * 2
        self.table = [[] for _ in my_range(self.size)]
        self.count = 0

        for chain in previous:
            for patient in chain:
                self.insert(patient)

    def search(self, PatientID): #method to look for patient ID and print their details
        i = self.hash_func(PatientID)
        chain = self.table[i]
        for x in chain:
            if x.PatientID == PatientID:
                print(f"Found at index {i}...{x.display()}")
                return x
        print(f"Not able to retrieve patient ID {PatientID}") #raise error if ID cannot be found
        return None

    def delete(self, PatientID):  #method to remove details of a particular patient from table
        i = self.hash_func(PatientID)
        chain = self.table[i]
        for j, x in my_enumerate(chain):
            if x.PatientID == PatientID:
                del chain[j]
                self.count = self.count - 1
                print(f"Deleted row with ID {PatientID} from index {i}") #print message to show the process was successful
                return
        print(f"not able to retrieve Patient ID {PatientID}.") #raise error if ID does not exist

    def displayHashTable(self):  #method to print Hash Table with all the insertions
        print("\n########### Hash Table ###########\n")
        j = 0
        while j < self.size:
            chain = self.table[j]
            print(f">>>> Index {j} <<<<")

            if self.empty_chain(chain):
                print("[]\n") #print("[]") at indices where no patient ID is to be found

            else:
                for patient in chain:
                    print(patient.display())
                    print()
            j = j + 1
        print("##################################")

    def empty_chain(self, chain): #helper method for displayHashTable(self) - checks if a chain is empty
        for _ in chain:
            return False
        return True
