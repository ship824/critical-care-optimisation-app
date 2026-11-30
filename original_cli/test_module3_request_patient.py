"""
test_module3_request_patient.py

This file contains code to test the request_patient class in module3_request_patient.py, to ensure patient details are displayed in a structured way.
"""
from module3_request_patient import request_patient

def main():
    patient1 = request_patient(1, 3, 10) #call request_patient class
    patient2 = request_patient(2, 5, 30)
    print(patient1)
    print(patient2)

if __name__ == "__main__":
    main()
