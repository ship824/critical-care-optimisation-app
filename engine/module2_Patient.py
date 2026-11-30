"""
module2_Patient.py - Hash-Based Patient Lookup

This file contains a helper class for module2_HashTable.py, allowing patient information to be displayed with proper formatting.
"""
class patient():
    def __init__(self, PatientID, Name, Age, Department, UrgencyLevel, TreatmentStatus):  #determining patient attributes
        self.PatientID = PatientID
        self.Name = Name
        self.Age = Age
        self.Department = Department
        self.UrgencyLevel = UrgencyLevel
        self.TreatmentStatus = TreatmentStatus

    def display(self):  #method to display patient details with proper formatting
        return (
        f"Patient ID: {self.PatientID}\n"
        f"Patient Name:  {self.Name}\n"
        f"Patient Age:  {self.Age}\n"
        f"Department: {self.Department}\n"
        f"Urgency Level: {self.UrgencyLevel}\n"
        f"Treatment Status: {self.TreatmentStatus}\n"
        )

    def __str__(self):   #method to print patient details instead of memory addresses
        return (f"Patient ID: {self.PatientID}\n"
                f"Name: {self.Name}\n"
                f"Age: {self.Age}\n"
                f"Department: {self.Department}\n"
                f"Urgency Level: {self.UrgencyLevel}\n"
                f"Treatment Status: {self.TreatmentStatus}")

    def update_TreatmentStatus(self, new_TreatmentStatus):   #modify the treatment status of a patient
        self.TreatmentStatus = new_TreatmentStatus
        print(f"Treatment status changed to {new_TreatmentStatus} for Patient {self.Name}")


