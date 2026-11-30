"""
module3_request_patient.py

The file contains a helper class for module3_max_heap.py. It allows patient details to be displayed with proper formatting.
"""
class request_patient():
    def __init__(self, PatientID, UrgencyLevel, TreatmentTime): #determining attributes for request_patient class
        self.PatientID = PatientID
        self.UrgencyLevel = UrgencyLevel
        self.TreatmentTime = TreatmentTime
        self.Prioritise = (6 - UrgencyLevel) + 1000 / TreatmentTime

    def __str__(self):  #method to print patient details with proper formatting
        return f"(Patient ID: {self.PatientID}, UrgencyLevel: {self.UrgencyLevel}, Treatment Time: {self.TreatmentTime} minutes, Priority: {self.Prioritise:.3f})"
