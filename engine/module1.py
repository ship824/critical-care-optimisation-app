"""
module1.py - Graph-Based Hospital Navigation 

The Graph class contains necessary methods to promote efficient navigation for patient transfers and equipment movement within a hospital by modelling departments(nodes) and corridors(edges) as a graph. The file includes ideas and concepts used in Practical 06 - Graphs 
"""

#FIX: matplotlib import removed - the Graph class never used it, and dropping it keeps the
#     app dependency-free. Plotting lives in the browser now (original_cli/ still uses pyplot).
from my_functions import my_length, my_range, my_remove, my_pop, my_insert

class Graph():
    def __init__(self):
        self.adjacency_list = [] #creating an empty adjacency list
        self.last_route = None  #ADDED: holds the most recent dijkstra result for the interface

    def find(self, node):  #method to locate a specific department in adjacency list, where node represents a department
        for i in my_range(my_length(self.adjacency_list)): 
            if self.adjacency_list[i][0] == node:
                return i
        return -1

    def add_node(self, node):  #method to insert department(node) within graph if not already present
        if self.find(node) == -1:
            self.adjacency_list.append([node, []])

    def add_edge(self, u, v, w): #method to insert corridor(edge) within graph
        self.add_node(u)
        self.add_node(v)
        ui = self.find(u) #ui refers to the index of source node u
        vi = self.find(v) #vi refers to the index of destination node v

        found = False
        for n in self.adjacency_list[ui][1]: #verifying presence of edge to be added at source node
            if n[0] == v:
                n[1] = w
                found = True
        if found == False:
            self.adjacency_list[ui][1].append([v, w])

        found = False
        for n in self.adjacency_list[vi][1]:  #verifying presence of edge to be added at destination node
            if n[0] == u:
                n[1] = w
                found = True
        if found == False:
            self.adjacency_list[vi][1].append([u, w])

    def display(self): #method to display adjacency list
        print("\n\n\n### Adjacency list ### ")
        for node in self.adjacency_list:
            row = " " + node[0] + ": "  #formatting list
            for edge in node[1]:
                row = row + edge[0] + "(" + str(edge[1]) + " minutes), "
            print(row[:-2], "\n") #adding new line after every row - all nodes included except the last 2

    def bfs(self, start):  #method to determine breadth first search traversal(bfs)
        visited = []
        queue = [[start, 0]]
        levels = []
        print("\n\n\n### BFS results with levels ###")

        while my_length(queue) > 0:
            current, level = queue[0][0], queue[0][1]  #uses queue logic from Practicals
            queue = queue[1:]

            already_visited = False
            for v in visited:
                if v == current:
                    already_visited = True  #determine if node has already been visited or not

            if already_visited == False:
                visited.append(current)  #add node to queue


                while my_length(levels) <= level: #level refers to distance from the start node
                    levels.append([])
                levels[level].append(current) #add current node to list where all nodes are at a certain level(explores each level layer by layer)

                idx = self.find(current)
                if idx != -1:
                    for edge in self.adjacency_list[idx][1]:
                        if edge[0] not in visited:
                            queue.append([edge[0], level + 1]) #adds neighbour node to queue and level number
        for i in my_range(my_length(levels)):
            print(" Level", i, ":", levels[i], "\n") #adding new line after each level
        return levels  #ADDED: returned so the interface can draw the levels; printing is unchanged

    def dfs_cycle(self):
        print("\n\n\n### DFS ### ") #method to display depth-first search traversal
        visited = []
        cycles = []

        def dfs(node, parent, path):  #algorithm using stack logic from Practicals
            visited.append(node)
            path.append(node)

            idx = self.find(node) #node does not exist
            if idx == -1:
                return

            for edge in self.adjacency_list[idx][1]:
                neigh = edge[0]
                in_visited = False  #flag variable to show that node has not been visited yet

                for v in visited:
                    if v == neigh:
                        in_visited = True #update node to 'visited' status

                if not in_visited:
                    dfs(neigh, node, path) #continue traversal while node not yet visited

                elif neigh != parent:  #fouund a previously visited node which is not the previous one
                    if neigh in path:
                        start = path.index(neigh)
                        cycle = path[start:] + [neigh]

                        already_visited = False
                        for c in cycles:
                            if c == cycle:
                                already_visited = True
                        if already_visited == False:
                            cycles.append(cycle)  #add cycle to list of cycles
            last_item, trimmed = my_pop(path)  #used my own function my_pop
            path[:] = trimmed  #FIX: my_pop returns a new list, so rebinding "path" only changed
                               #this call's local name and the recursion never backtracked. Writing
                               #the trimmed list back in place removes the node from the shared path.

        for node in self.adjacency_list:
            n = node[0]
            if n not in visited:
                dfs(n, None, [])

        for i in my_range(my_length(cycles)):
            print(" Cycle", i + 1, ":", cycles[i], "\n")
        print("\n")
        return cycles  #ADDED: returned so the interface can list the cycles; printing is unchanged

    def dijkstra(self, start, end):      #method to determine shortest path
        print("\n\n\n### Dijkstra from", start, "to", end, " ###")
        nodes = []
        for n in self.adjacency_list:
            nodes.append(n[0])

        distance = []
        previous = []
        for i in my_range(my_length(nodes)):
            distance.append(999999) #refers to unreachable node
            previous.append(None)

        start_i = self.find(start)
        end_i = self.find(end)

        if start_i == -1 or end_i == -1:
            print("Invalid departments") #if departments do not exist
            self.last_route = None  #ADDED
            return

        distance[start_i] = 0
        unvisited = nodes.copy() #makes a separate copy of all nodes to be able to track nodes that have not yet been visited

        while my_length(unvisited) > 0:
            min_dist = 999999  #unknown distance from source to node
            min_node = None

            for n in unvisited:
                idx = self.find(n)
                if distance[idx] < min_dist:
                    min_dist = distance[idx]
                    min_node = n

            if min_node is None:
                break #part of proper Dijkstra logic - to prevent algorithm from looping endlessly

            unvisited = my_remove(unvisited, min_node)
            idx = self.find(min_node)

            for edge in self.adjacency_list[idx][1]:
                neigh = edge[0]
                w = edge[1]
                ni = self.find(neigh)
                if neigh in unvisited:
                    new_d = distance[idx] + w
                    if new_d < distance[ni]:
                        distance[ni] = new_d
                        previous[ni] = min_node

        path = []
        node = end
        while node != None:
            path = my_insert(path, 0, node)
            ni = self.find(node)
            node = previous[ni]

        print(" Path:", "-> ".join(path)) #insert "->" between departments
        print("\n Total walking time: ", distance[end_i], "minutes")
        #ADDED: the total and the per-department distances are only printed above, so they are
        #also stored here for the interface to read. The return value is unchanged (still the path)
        #so interact_with_module1.py keeps working exactly as before.
        self.last_route = {
                "path": path,
                "total": distance[end_i],
                "reachable": distance[end_i] < 999999,
                "distances": [[nodes[i], distance[i]] for i in my_range(my_length(nodes))],
        }
        return path




