"""
test_module1.py - test code for module1.py

This file tests the methods in module1.py(add_node, add_edge, bfs, dfs_cycle, display adjacency list and djkstra algorithm)
"""

from module1 import Graph
import matplotlib.pyplot as plt
from my_functions import my_length, my_range

g = Graph()

edges = [
        ["Emergency", "ICU", 3],  #list of lists showing walking times between departments
        ["Emergency", "OperatingTheatre", 5],
        ["Emergency", "Outpatient", 12],
        ["Emergency", "Radiology", 6],
        ["ICU", "OperatingTheatre", 2],
        ["ICU", "Laboratories", 6],
        ["Radiology", "Laboratories", 7],
        ["Laboratories", "Wards", 3],
        ["Wards", "Pharmacy", 4],
        ["Outpatient", "Pharmacy", 8],
        ["Outpatient", "Radiology", 9],
]

for e in edges:
    g.add_edge(e[0], e[1], e[2])

g.add_node("Administration")  #isolated department

g.display()

g.bfs("Emergency") #determine breadth first seach traversal starting from emergency
g.dfs_cycle() #determine depth first search traversal
path = g.dijkstra("OperatingTheatre", "Laboratories") #Determine shortest path between OperatingTheatre and laboratories


positions = {
        "ICU": (0, 0),   #dictionary showing the coordinates of departments to be plotted
        "Emergency": (2, 2),
        "OperatingTheatre": (2, -2),
        "Radiology": (5, 1),
        "Laboratories": (6, -1),
        "Wards": (8, -2),
        "Pharmacy": (10, -1),
        "Outpatient": (5, -3),
        "Administration": (10, 3)
}

plt.figure(figsize = (10, 6)) #determining figure size
for node in g.adjacency_list:
    u = node[0]
    for edge in node[1]:
        v, w = edge[0], edge[1]
        x1, y1 = positions[u]
        x2, y2 = positions[v]
        plt.plot([x1, x2], [y1, y2], "k-", alpha = 0.6)
        plt.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), color = "blue", fontsize = 12) #specifying font size and colour for walking times

#shortest path in red for visibility
for i in my_range(my_length(path) - 1):
    u, v = path[i], path[i + 1]
    x1, y1 = positions[u]
    x2, y2 = positions[v]
    plt.plot([x1, x2], [y1, y2], "r-", linewidth = 2)

#Drawing departments in pink
for node in positions:
    x, y = positions[node]
    plt.scatter(x, y, s = 300, color = "pink")
    plt.text(x, y + 0.2, node, ha = "center", fontsize = 15)

plt.title("### Hospital Graph ###")
plt.axis("off")
plt.show()



