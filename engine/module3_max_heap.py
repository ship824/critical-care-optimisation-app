"""
module3_max_heap

The file implements algorithm for maximum heap, which ensures that the next highest priority case is always displayed first. Maximum heap ensures that the maximum value(in this case the priority) is always at the root(index 0), so it enables easy retrieval of emergency cases. However, the algorithm used in this code only ensures that the highest priority patient is at the top; It does not sort the priority values in descending order.

Update strategy - explained in interact_with_module3.py
"""
from module3_request_patient import request_patient
from my_functions import my_length, my_pop

class max_heap():
    def __init__(self): #determining attribute
        self.heap_array = []

    def is_empty(self):  #method to verify if array is empty
        if my_length(self.heap_array) == 0:
            return True
        else:
            return False

    def print_heap_array(self, comment=""):  #method to display heap structure with enhanced formatting
        if comment:
            print(comment)
        print([p.PatientID for p in self.heap_array])

        if not self.heap_array:
            print("Heap is empty\n") #printing message if heap is empty
            return

        print("\n")
        print(f"{'Patient ID':<25} {'Urgency level':<25} {'Treatment time':<25} {'Priority':<23}")
        print("=" * 100)
        for req in self.heap_array:
            print(f"{req.PatientID:<25} {req.UrgencyLevel:<25} {req.TreatmentTime:<25} {req.Prioritise:<23.2f}")
        print("=" * 100)


    def insert(self, request: request_patient): #method to insert patient cases into heap
        self.heap_array.append(request)
        self.bubble_up(my_length(self.heap_array) - 1)
        self.print_heap_array("***Array of IDs after insertion***")

    def top(self):  #method to view highest priority case
        if self.heap_array:
            return self.heap_array[0]
        return None

    def bubble_up(self, i):  #private method to ensure heap property is restored(swapping an index with its parent index as long as it is larger)
        parent = (i - 1) // 2
        while i > 0 and self.heap_array[i].Prioritise > self.heap_array[parent].Prioritise:
            self.heap_array[i], self.heap_array[parent] = self.heap_array[parent], self.heap_array[i]
            i = parent
            parent = (i - 1) // 2

    def bubble_down(self, i): #private method to ensure heap property is restored(when the root is removed)
        size = my_length(self.heap_array)
        highest = i

        while True:
            left = 2 * highest + 1
            right = 2 * highest + 2
            new_highest = highest

            if left < size and self.heap_array[left].Prioritise > self.heap_array[new_highest].Prioritise:
                new_highest = left
            if right < size and self.heap_array[right].Prioritise > self.heap_array[new_highest].Prioritise:
                new_highest = right

            if new_highest == highest:
                return

            #print(f"Swapping {self.heap_array[highest].PatientID} with {self.heap_array[new_highest].PatientID}") - used for debugging
            self.heap_array[highest], self.heap_array[new_highest] = self.heap_array[new_highest], self.heap_array[highest]
            highest = new_highest

    def priority_extraction(self): #method to extract priority cases step by step
        if not self.heap_array:
            return None
        peek = self.heap_array[0]

        last, updated_list = my_pop(self.heap_array)
        self.heap_array = updated_list

        if self.heap_array:
            self.heap_array[0] = last
            self.bubble_down(0)
        print("\n")
        self.print_heap_array("***Array of patient IDs after extraction by priority***")
        return peek
