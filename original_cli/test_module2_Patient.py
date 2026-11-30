"""
test_module2_Patient.py - test code for module2_Patient.py

The file tests the update_TreatmentStatus method and the way patient information is displayed.
"""
from module2_Patient import patient

def main():

    patient_1 = patient(200, "Shipra", 20, "ICU", 4, "Ongoing")

    patient_1.display() #call display method
    print()

    patient_1.update_TreatmentStatus("Recovered") #call update_TreatmentStatus method

if __name__ == "__main__":
    main()
