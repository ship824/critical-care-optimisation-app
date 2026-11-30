"""
test_module3_max_heap.py

The file contains code to test the methods in max_heap class in module3_max_heap.py
"""
from module3_max_heap import max_heap
from module3_request_patient import request_patient
from module2_read_csv import read_csv
from my_functions import my_length, my_range

def main():
    print("\n")
    print("\t\t\t ### LOADING HASH TABLE ### \t\t\t")
    print("---------------------------------------------------------------------------------------------------------------------------------------------------------------")
    table = read_csv("patients.csv") #read in and print contents of csv file

    heap = max_heap()

    patient_ids = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] #list of patient ids
    treatment_times = [10, 110, 30, 40, 20, 15, 70, 80, 90, 100] #list pf treatment times
    print("\n")
    print("\t\t\t ### TESTING FUNCTION FOR HEAP INSERTION ### \t\t\t")
    for x in my_range(my_length(patient_ids)):
        patient_id = patient_ids[x]
        treatment_time = treatment_times[x]
        
        active_statuses = ["critical", "admitted"]
        print("-----------------------------------------------------------------------------------------------------------------------------------------------------------")
        print(f"\nRetrieving ID {patient_id}...")
        patient = table.search(patient_id) #testing search method

        if patient is None:
            print(f"\nERROR: Patient ID {patient_id} not found.\n") #handling error is patient ID is non-existent
        else:
            if patient.TreatmentStatus.lower() in active_statuses:
                 req = request_patient(patient.PatientID, patient.UrgencyLevel, treatment_time)
                 print(f"Creating request: ID = {req.PatientID}, Urgency Level = {req.UrgencyLevel}, treatment time = {req.TreatmentTime}, Priority = {req.Prioritise:.2f}")



                 heap.insert(req) #testing insert method
                 print(f"Inserted patient {patient.PatientID} with priority {req.Prioritise:.3f} into heap")

            else:
                print(f"\nERROR: Cannot schedule treatment for patient with {patient_id} as the latter's treatment status is inactive\n")

    print("\nPrinting final heap state...")
    heap.print_heap_array() #testing print_heap_array method
    print("\n\n")

    print("\t\t\t ### EXTRACTING PATIENTS BY PRIORITY ORDER ### \t\t\t")
    while not heap.is_empty():
        print("----------------------------------------------------------------------------------------------------------------------------------------------------")
        highest = heap.priority_extraction() #testing heap.priority_extraction() method
        print(f"Treating Patient having ID: {highest.PatientID}"
              f"(Urgency: {highest.UrgencyLevel}, "
              f"Treatment Time: {highest.TreatmentTime}, "
              f"Priority: {highest.Prioritise:.3f})")
    print("\nAll patients IDs have been extracted by priority")



if __name__ == "__main__":
    main()
