"""
interact_with_module2.py

The code reads in content in patients.csv and provides an interactive menu for Hash Table, implemented in module2_HashTable.py. It allows the user to insert or delete a patient, search for patient details and display Hash table to see the changes.
"""
from module2_read_csv import read_csv, save_csv 
from module2_HashTable import HashTable
from module2_Patient import patient
import time

def main():
    table = read_csv("patients.csv") #read in csv file named patients.csv
    print("\n##### INTERACTIVE MENU FOR PATIENT DATABASE ####\n")
    print("\n1: Add a patient\n2: Remove a patient\n3: Search for a patient\n4 :Display Hash Table\n5: Exit")

    choice = input("\nEnter your choice...")

    while choice != "5":
        if choice == "1":  #code for inserting patient details
            try:
                valid_ID = False
                while not valid_ID:
                    try:
                        PatientID = int(input("Enter ID of patient..."))
                        if PatientID <= 0:
                            print("Patient ID must be a positive number") #handling error if ID entered is negative
                        else:
                            valid_ID = True
                    except ValueError:
                        print("ID should be a number") #handling error if ID is not a number

                Name = input("Enter name of patient...")
                while Name == "":
                    print("Name cannot be empty")   #handling error if the "name" field is empty
                    Name = input("Enter name of patient....")

                valid_Age = False
                while not valid_Age:
                    try:
                        Age = int(input("Enter age of patient..."))
                        if 0 <= Age <= 110:    #handling error if age entered is less than 0 or greater than 110
                            valid_Age = True
                        else:
                            print("Age must be between 1 and 110")
                    except ValueError:
                        print("Age should be a number") #handling error if age is not a number

                Department = input("Enter department(eg. ICU)...")
                while Department == "":
                    print("Department cannot be empty") #handling error if the "department" field is empty
                    Department = input("Enter department(eg. ICU)...")

                valid_UrgencyLevel = False
                while not valid_UrgencyLevel:
                    try:
                        UrgencyLevel = int(input("Enter the urgency level of patient(1-5) where an urgency level of 1 means the patient is critical and an urgency level of 5 means the patient is recovering..."))
                        if 1 <= UrgencyLevel <= 5:
                            valid_UrgencyLevel = True
                        else:
                            print("Urgency level must be between 1(very critical) to 5(recovering)") #handling error if urgency level is out of bounds
                    except ValueError:
                        print("Enter a valid number between 1 to 5")

                TreatmentStatus = input("Enter treatment status of patient(eg. admitted)...") 
                while TreatmentStatus == "":
                    print("Treatment Status cannot be empty") #handling error if the "treatment status" field is empty
                    TreatmentStatus = input("Enter treatment status of patient(eg. admitted)...")
                table.insert(patient(PatientID, Name, Age, Department, UrgencyLevel, TreatmentStatus))

            except Exception as e:
                print(f"ERROR: {e}") #handles error due to duplicate IDs
            choice = input("\nEnter your choice...")

        elif choice == "2": #code for removing patient
            try:
                PatientID = int(input("Enter ID of patient to remove..."))
                table.delete(PatientID)
            except ValueError:
                print("Invalid data type") #handling error if ID entered by user is not an integer
            except Exception as e:
                print(f"ERROR: {e}")

            choice = input("\nEnter your choice...")
        elif choice == "3":  #code to search for details of a particular patient and the time taken to do so
            try:
                PatientID = int(input("Enter ID of patient whose details you wish to know...")) 
                start_time = time.time()
                table.search(PatientID)
                end_time = time.time()
                time_taken = end_time - start_time
                print(f"Time taken to search: {time_taken}s")
            except ValueError:
                print("Invalid data type") #handling error if ID entered by user is not an integer
            except Exception as e:
                print(f"ERROR: {e}")
            choice = input("\nEnter your choice...")

        elif choice == "4":  #code for displaying hash table
            try:
                table.displayHashTable()
            except Exception as e:
                print(f"ERROR: {e}")
            choice = input("\nEnter your choice...")
        else:
            print("Invalid input")  #handling error if user enters any input other than 1 to 5
            choice = input("\nEnter your choice...")
          

    print("See you later") #exits program when user selects option 5

if __name__ == "__main__":
    main()


