"""
interact_with_module3.py

The file contains code to allow the user to view patient IDs in heap, update the urgency level and treatment time of a patient and view the step by step extraction of patient IDs by priority order. Here also, the "display" option will not output the priority values in descending order. Algorithm is meant to only ensure that the next priority case is at the top.
"""
from module3_request_patient import request_patient
from module3_max_heap import max_heap
from module2_HashTable import HashTable
from module2_read_csv import read_csv
from my_functions import my_range, my_length

def main():
    heap = max_heap()
    print("\n")
    print("\t\t\t ### LOADING HASH TABLE ### \t\t\t")
    print("-------------------------------------------------------------------------------------------------------------------------------------------------------------")
    table = read_csv("patients.csv")

    patient_ids = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] #list of patient ids of first 10 patients in hash table
    treatment_times = [10, 110, 30, 40, 20, 15, 70, 80, 90, 100] #list of treatment times for these patients based on urgency levels(from module 2)

    for x in my_range(my_length(patient_ids)):
        patient_id = patient_ids[x]
        treatment_time = treatment_times[x]
        active_statuses = ["critical", "admitted"]
        print("---------------------------------------------------------------------------------------------------------------------------------------------------------")

        print(f"\nRetrieving Patient ID {patient_id}...")
        patient = table.search(patient_id)

        if patient is None:
            print(f"ERROR: Patient ID {patient_id} not found.") #handling error if a patient ID is non-existent
        
        else:
            if patient.TreatmentStatus.lower() in active_statuses:
                req = request_patient(patient.PatientID, patient.UrgencyLevel, treatment_time)
                heap.insert(req)
                print(f"Inserted {req.PatientID} with priority {req.Prioritise:.3f}")
            else:
                print(f"ERROR: Cannot schedule treatment for patient having ID {patient.PatientID} as the latter is inactive") #handling error if a patient is not active


    print("\nHeap after all insertions:")
    heap.print_heap_array()
    print("--------------------------------------------------------------------------------------------------------------------------------------------------------------")
    print("\t\t\t ### MENU FOR INTERACTION WITH HEAP ###\t\t\t")
    print("--------------------------------------------------------------------------------------------------------------------------------------------------------------")

    print("\n1: Display all patient IDs in heap\n2: Update Urgency Level and treatment time for a patient\n3: View the step by step extraction of patient IDs by priority order\n4: Exit")

    choice = input("Enter your choice...")

    while choice != "4":
        if choice == "1":  #code for displaying al IDs in heap, that is, with the highest priority case at the top
            heap.print_heap_array()
            choice = input("\nEnter your choice...")

        elif choice == "2":  #code for modifying urgency level and treatment time of a patient
            try:
                PatientID = int(input("Enter patient ID for which you wish to update the urgency level..."))
                patient = table.search(PatientID)
                if patient is None:
                    print("Patient ID {PatientID} not found}") #handling error if ID is non-existent
                else:
                    try:
                        new_urgency = int(input("Enter new urgency level..."))
                        if new_urgency < 1 or new_urgency > 5:
                            print("ERROR: Urgency level should be between 1 to 5 inclusive") #handling error if urgency level is out of bounds
                        else:
                            patient.UrgencyLevel = new_urgency
                            table.delete(PatientID)
                            table.insert(patient)
                            heap.heap_array = [req for req in heap.heap_array if req.PatientID != PatientID]

                            if patient.TreatmentStatus.lower() in active_statuses:
                                try:
                                    treatment_time = int(input("Enter new treatment time for patient(in minutes)..."))
                                    if treatment_time < 0:
                                        print("ERROR: Treatment time should be positive") #handling error if treatment time is invalid
                                    else:
                                        req = request_patient(patient.PatientID, patient.UrgencyLevel, treatment_time)
                                        heap.insert(req)
                                        print(f"Patient {PatientID} reinserted into heap with new urgency {new_urgency}")
                                except ValueError as e:
                                    print(f"ERROR: {e}")
                            else:
                                print("Since patient is not active, the latter's ID cannot be inserted into heap") #handling error if user wants to update the urgency level of an inactive patient 

                    except ValueError:
                        print("ERROR: Urgency level should be a number") #handling error if urgency level is not an integer
            except ValueError:
                print("ERROR: Patient ID should be a number")
            choice = input("\nEnter your choice...")

        elif choice == "3": #code for printing the step by step extraction of priority cases by priority order
            print("\n====================== PRINTING THE STEP BY STEP EXTRACTION OF PATIENTS IDs BY PRIORITY ORDER ======================\n")
            temp_heap = max_heap()
            temp_heap.heap_array = heap.heap_array.copy()
            extracted_list = []
            while not temp_heap.is_empty():
                p = temp_heap.priority_extraction()
                extracted_list.append(p)
            choice = input("\nEnter your choice....")

        else:
            print("ERROR: Invalid input") #handling error if user enter any input other than 1 to 4
            choice = input("\nEnter your choice....")

    print("See you later") #exits program if user selects option 4

if __name__ == "__main__":
    main()

