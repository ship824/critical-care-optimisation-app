"""
interact_with_module1.py - code to take user input to interact with graph

This file provides an interactive menu to insert additional corridors and departments, display an updated adjacency list and implement the djkstra algorithm for departments of the user's choice. The code also involves robust error handling.
"""

from module1 import Graph
import matplotlib.pyplot as plt
from my_functions import my_length, my_range, my_isdigit

g = Graph()  #calling the Graph class

edges = [
        ["emergency", "icu", 3],                 #list of lists determining walking times between hospital departments
        ["emergency", "operatingtheatre", 5],
        ["emergency", "outpatient", 12],
        ["emergency", "radiology", 6],
        ["icu", "operatingtheatre", 2],
        ["icu", "laboratories", 6],
        ["radiology", "laboratories", 7],
        ["laboratories", "wards", 3],
        ["wards", "pharmacy", 4],
        ["outpatient", "pharmacy", 8],
        ["outpatient", "radiology", 9],
]

for e in edges:
    g.add_edge(e[0].lower(), e[1].lower(), e[2])

g.add_node("administration")  #department which is isolated

g.display()  #displaying adjacency list

path = g.dijkstra("operatingtheatre", "laboratories") #determining shortest path between operating theatre and laboratories


positions = {            #coordinates of nodes(departments) to be plotted on graph
        "icu": (0, 0),
        "emergency": (2, 2),
        "operatingtheatre": (2, -2),
        "radiology": (5, 1),
        "laboratories": (6, -1),
        "wards": (8, -2),
        "pharmacy": (10, -1),
        "outpatient": (5, -3),
        "administration": (10, 3)
}

plt.figure(figsize = (10, 6))   #creating figure for matplotlib graph
for node in g.adjacency_list:
    u = node[0]
    for edge in node[1]:
        v, w = edge[0], edge[1]
        x1, y1 = positions[u]
        x2, y2 = positions[v]
        plt.plot([x1, x2], [y1, y2], "k--", alpha = 0.6) #drawing corridors
        plt.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), color = "blue", fontsize = 12) #printing walking times(in minutes)

#shortest path in red for visibility
for i in my_range(my_length(path) - 1):
    u, v = path[i], path[i + 1]
    x1, y1 = positions[u]
    x2, y2 = positions[v]
    plt.plot([x1, x2], [y1, y2], "r-", linewidth = 2)

#drawing departments
for node in positions:
    x, y = positions[node]
    plt.scatter(x, y, s = 300, color = "pink")
    plt.text(x, y + 0.2, node, ha = "center", fontsize = 15)

plt.title("### Hospital Graph ###") 
plt.axis("off")
plt.show()

print("\n### DYNAMIC INSERTION MENU FOR MODULE 1 ###")
print("\n1: Add new department\n2: Add new corridor\n3: Display adjacency list\n4: Find shortest path between 2 departments\n5: Exit")

choice = input("\nEnter your choice...")  #code for adding new department
while choice != "5":
    if choice == "1":
        try:
            node = input("Enter the name of the department you wish to add...")
            if my_isdigit(node):   #verifying if node is a number
                raise ValueError("Department name cannot be a number") #handling error when department name is not a string
            g.add_node(node)
            try:
                x = int(input("Enter its position along the x direction..."))
                y = int(input("Enter its position along the y direction..."))
            except ValueError:
                print("Position should be an integer") #handling error when position is not an integer
                continue #skip plotting in the case when position is not an integer
            positions[node] = (x, y)

            plt.figure(figsize = (10, 6))
            for node in g.adjacency_list:
                u = node[0]
                for edge in node[1]:
                    v, w = edge[0], edge[1]
                    x1, y1 = positions[u]
                    x2, y2 = positions[v]
                    plt.plot([x1, x2], [y1, y2], "k--", alpha = 0.6)
                    plt.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), color = "blue", fontsize = 12)


            for node in positions:
                x, y = positions[node]
                plt.scatter(x, y, s = 300, color = "pink")
                plt.text(x, y + 0.2, node, ha = "center", fontsize = 15)
            plt.axis("off")
            plt.title("### Hospital Graph ###")
            plt.show()
        except Exception as e:
            print(f"ERROR: {e}")
        choice = input("\nEnter your choice...")

    elif choice == "2":   #code for adding corridor and walking time
        try:
            source = input("Enter source department...").lower()
            dest = input("Enter destination department...").lower()
            time = int(input("Enter walking time(in minutes)..."))

            if g.find(source) == -1 or g.find(dest) == -1:   #handling error if department name is invalid
                print("ERROR: One or more departments not found")
                choice = input("\nEnter your choice...")
                continue   #needed to avoid bugs due to invalid input
            g.add_edge(source, dest, time)

            plt.figure(figsize=(10, 6))
            for node in g.adjacency_list:
                u = node[0]
                for edge in node[1]:
                    v, w = edge[0], edge[1]
                    x1, y1 = positions[u]
                    x2, y2 = positions[v]
                    plt.plot([x1, x2], [y1, y2], "k--", alpha = 0.6)
                    plt.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), color = "blue", fontsize = 12)

            for node in positions:
                x, y = positions[node]
                plt.scatter(x, y, s = 300, color = "pink")
                plt.text(x, y + 0.2, node, ha = "center", fontsize = 15)
            plt.axis("off")
            plt.title("### Hospital Graph ###")
            plt.show()

        except ValueError:
            print("ERROR: Walking time must be an integer")  #handling error if time is not an integer

        except Exception as e:
            print(f"ERROR: {e}")
        choice = input("\nEnter your choice...")

    elif choice == "3":  #code for determining shortest path between departments of the user's choice
        g.display()
        choice = input("\nEnter your choice...")

    elif choice == "4":
        try:
            source = input("Enter department from which you want to find shortest path...").lower()
            dest = input("Enter department to which you want to find shortest path...").lower()
            path = g.dijkstra(source, dest)
        except Exception as e:
            print(f"ERROR: {e}")
        choice = input("\nEnter your choice...")

    else:
        print("Invalid input")  #handling error if user enters any input other than 1 to 5
        choice = input("\nEnter your choice...")
print("See you later") #exits program when user chooses option 5


