"""
module2_read_csv.py

This file contains code to read in a csv file, insert details about a new patient and save the initial and new contents to another csv file to avoid overwriting the original contents.
It includes ideas and concepts from Practical 07 - Hash Table.
"""

from module2_Patient import patient
from module2_HashTable import HashTable
from my_functions import my_length
import csv

def read_csv(file): #function to read in and print the details in  a csv file
    table = HashTable(5)
    with open(file, newline = "") as csvfile:
        readme = csv.reader(csvfile)
        next(readme)
        for line in readme:
            if line and my_length(line) == 6:
                PatientID, Name, Age, Department, UrgencyLevel, TreatmentStatus = line
                x = patient(int(PatientID), Name, int(Age), Department, int(UrgencyLevel), TreatmentStatus)
                table.insert(x)
    return table

def save_csv(table, file): #function to save the changes in another file to prevent overwriting the contents of the original one
    with open(file, mode = "w", newline = "") as csvfile:
        writeme = csv.writer(csvfile)
        writeme.writerow(["PatientID", "Name", "Age", "Department", "UrgencyLevel", "TreatmentStatus"])

        for chain in table.table:
            for x in chain:
                writeme.writerow([x.PatientID, x.Name, x.Age, x.Department, x.UrgencyLevel, x.TreatmentStatus])


        


