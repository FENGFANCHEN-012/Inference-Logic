import random
import math
import copy
from collections import deque
from util import Node, StackFrontier, QueueFrontier

# 1. GRAPH DATA 



graph_today = {
    "Changi Airport": [("Expo", 4)],
    "Expo": [("Changi Airport", 4), ("Tanah Merah", 2), ("Tampines", 7)],
    "Tanah Merah": [("Expo", 4), ("Sungei Bedok", 5), ("Paya Lebar", 9)],
    "Sungei Bedok": [("Tanah Merah", 5)],
    "Paya Lebar": [("Tanah Merah", 9), ("Bugis", 5)],
    "Bugis": [("Paya Lebar", 5), ("City Hall", 2)],
    "City Hall": [("Bugis", 2), ("Dhoby Ghaut", 2)],
    "Dhoby Ghaut": [("City Hall", 2), ("Orchard", 3), ("Chinatown", 3)],
    "Orchard": [("Dhoby Ghaut", 3), ("Botanic Gardens", 4)],
    "Botanic Gardens": [("Orchard", 4), ("Buona Vista", 4), ("Bishan", 5)],
    "Buona Vista": [("Botanic Gardens", 4), ("HarbourFront", 6)],
    "HarbourFront": [("Buona Vista", 6), ("Chinatown", 4)],
    "Chinatown": [("Dhoby Ghaut", 3), ("HarbourFront", 4)],
    "MacPherson": [("Serangoon", 5)],
    "Serangoon": [("MacPherson", 5), ("Bishan", 6)],
    "Bishan": [("Serangoon", 6), ("Botanic Gardens", 5)],
    "Tampines": [("Expo", 7)]
}


# ensure future graph is independent
graph_future = copy.deepcopy(graph_today)
graph_future["Changi Terminal 5"] = [("Sungei Bedok", 5), ("Hougang", 6)]
graph_future["Sungei Bedok"].append(("Changi Terminal 5", 5))
graph_future["Hougang"] = [("Changi Terminal 5", 6), ("Serangoon", 6)]
if "Serangoon" in graph_future:
    graph_future["Serangoon"].append(("Hougang", 6))  # ensure there is route from hougang to serangoon no dead end


INTERCHANGE_STATIONS = {"Tanah Merah", "Paya Lebar", "Dhoby Ghaut", "Botanic Gardens", "Serangoon"}


CROWDED_STATIONS = {
    "Bugis", "City Hall", "Dhoby Ghaut", "Changi Airport", "Changi Terminal 5",
}


DEFAULT_TRANSFER_PENALTY = 1
DEFAULT_CROWDING_PENALTY = 1


# 2. basic preparation

def build_edge_map(graph):
    w = {}
    for current, neighbour in graph.items():
        w.setdefault(current, {})
        for v, c in neighbour:
            w[current][v] = c
    return w



def route_cost(path, w, transfer_w, crowd_w):
    """
  
    Total Cost = Travel Time + (Transfers * Weight) + (Crowds * Weight)
    """
    if not path or len(path) < 2:
        return float("inf")

    time_sum = 0
    for i in range(len(path) - 1):
        u, v = path[i], path[i+1]
        
        if u not in w or v not in w[u]:
            return float("inf")
        time_sum += w[u][v]

    # find out transfer station count
    transfer_count = 0
    crowd_count = 0
    
    for node in path[1:-1]:  
      if node in INTERCHANGE_STATIONS:
         transfer_count += 1
      if node in CROWDED_STATIONS:
         crowd_count += 1
         
         
    # find cost based on weight
    total_cost = time_sum + (transfer_count * transfer_w) + (crowd_count * crowd_w)
    return total_cost


# use bfs find the route from start to goal 
def bfs_path(graph, start, goal):
    start_node = Node(state=start, parent=None, action=None)
    frontier = QueueFrontier()
    frontier.add(start_node)
    visited = {start}

    while not frontier.empty():
        node = frontier.remove()

        # goal test
        if node.state == goal:
            # reconstruct path by following parent pointers
            path = []
            while node is not None:
                path.append(node.state)
                node = node.parent
            path.reverse()
            return path

        # expand neighbours
        for neighbour, _cost in graph.get(node.state, []):
            if neighbour not in visited:
                visited.add(neighbour)
                child = Node(state=neighbour, parent=node, action=None)
                frontier.add(child)

    return None


# use DFS generate the neighbour route for local search and SA
def random_path(graph, start, goal, max_steps=30, max_iters=2000):


    start_node = Node(state=start, parent=None, action=0)  
    frontier = StackFrontier()
    frontier.add(start_node)
    visited = set()  
    iters = 0
    while not frontier.empty() and iters < max_iters:
        iters += 1
        node = frontier.remove()
    
        depth = node.action
        if depth > max_steps:
            continue

        # goal test
        if node.state == goal:
            path = []
            while node is not None:
                path.append(node.state)
                node = node.parent
            return path[::-1]

        neighbours = list(graph.get(node.state, []))
        random.shuffle(neighbours)  

        for neighbour, _cost in neighbours:
           
            if neighbour not in visited:
                visited.add(neighbour)
                child = Node(state=neighbour, parent=node, action=depth + 1)
                frontier.add(child)

    return None





# 3. improved using SA and local search


def neighbor_path(graph, current_path, goal):
    """
    Local Search
    """
    if len(current_path) < 3: return current_path[:]
    
    # cut off route randomly
    cut_idx = random.randint(0, len(current_path) - 2)
    prefix = current_path[:cut_idx+1]
    banned = set(prefix)
    
    # find suffix
    for _ in range(15):
        suffix = random_path(graph, prefix[-1], goal, max_steps=20)
        if suffix:
            suffix_nodes = suffix[1:]
           
            if not any(x in banned for x in suffix_nodes):
                return prefix + suffix_nodes
            
    return current_path[:]


def local_search_route(graph, start, goal, t_weight, c_weight, iters=500):

    w = build_edge_map(graph)

    current_path = bfs_path(graph, start, goal)  # baseline feasible start
    if not current_path:
        return None, float("inf")

    current_cost = route_cost(current_path, w, t_weight, c_weight)
    best_path = current_path[:]
    best_cost = current_cost

    for _ in range(iters):
        new_path = neighbor_path(graph, current_path, goal)
        new_cost = route_cost(new_path, w, t_weight, c_weight)

        if new_cost < current_cost:
            current_path, current_cost = new_path, new_cost   # only accept better
            if current_cost < best_cost:
                best_path, best_cost = current_path[:], current_cost

    return best_path, best_cost




def simulated_annealing_route(graph, start, goal, t_weight, c_weight, T=100, alpha=0.98, steps=50):
    """
   Simulated Annealing 
    """
    w = build_edge_map(graph)
    current_path = bfs_path(graph, start, goal) # Initial solution generated by BFS 
    if not current_path: 
        return None, float("inf")
    current_cost = route_cost(current_path, w, t_weight, c_weight)
    
    best_path = current_path[:]
    best_cost = current_cost
    
    # initilize temperature
    
   

    # temperature decrease 
    while T > 0.5:
        for _ in range(steps):
            
            new_path = neighbor_path(graph, current_path, goal)
            new_cost = route_cost(new_path, w, t_weight, c_weight)
            
            d = new_cost - current_cost
            
            # accept if it is better
            if d < 0:
                current_path, current_cost = new_path, new_cost
                if current_cost < best_cost:
                    best_path, best_cost = current_path[:], current_cost
                    
            # accept based on probability 
            else:
                p = math.exp(-d / T)
                if random.random() < p:  #based on probaility 
                    current_path, current_cost = new_path, new_cost
                    
        T *= alpha # decrease t
        
    return best_path, best_cost


# 4.  DEMO 


if __name__ == "__main__":
    
    start_node = "Changi Airport"
    goal_node = "MacPherson"
    print(f"Route: from {start_node} to {goal_node}\n")
    broken_edge = ("Tanah Merah", "Sungei Bedok")
    disrupted_graph = copy.deepcopy(graph_future)
    
    disrupted_graph["Paya Lebar"].append(("Shuttle1", 1))
    disrupted_graph["Shuttle1"] = [("Paya Lebar", 1), ("Shuttle2", 1)]  #
    disrupted_graph["Shuttle2"] = [("Shuttle1", 1), ("Shuttle3", 1)]
    disrupted_graph["Shuttle3"] = [("Shuttle2", 1), ("Dhoby Ghaut", 1)]
    disrupted_graph["Dhoby Ghaut"].append(("Shuttle3", 1))

    
    u, v = broken_edge
    

    # Remove the disrupted connection from the graph
    if u in disrupted_graph:
        updated_edges = []

        for neighbour, cost in disrupted_graph[u]:
            if neighbour != v:
                updated_edges.append((neighbour, cost))

        disrupted_graph[u] = updated_edges

    if v in disrupted_graph:
        updated_edges = []

        for neighbour, cost in disrupted_graph[v]:
            if neighbour != u:
                updated_edges.append((neighbour, cost))

        disrupted_graph[v] = updated_edges

    print(f"Service Disruption: {u} <-> {v} suspended")
    
    # 1. select preference
    print("Please select your optimization preference:")
    print(" Minimize Transfers")
    print(" Minimize Crowd")
    
    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
   
        user_t_weight = 100 # increase 
        user_c_weight = DEFAULT_CROWDING_PENALTY
        print("Transfer Penalty is 20")
        
        w = build_edge_map(disrupted_graph)
        baseline_path = bfs_path(disrupted_graph, start_node, goal_node)
        baseline_cost = route_cost(baseline_path, w, user_t_weight, user_c_weight) if baseline_path else float("inf")
        print("\n=== Baseline BFS path ===")
        if baseline_path:
            print("Baseline Path:", " -> ".join(baseline_path))
            print("Baseline Cost:", baseline_cost)
        else:
                print("No baseline path found by BFS.")
                
                
        # improved model:
        
        
        local_path, local_score = local_search_route( disrupted_graph, start_node, goal_node, t_weight= user_t_weight, c_weight=user_c_weight)
        sa_path, sa_score = simulated_annealing_route(disrupted_graph, start_node, goal_node, t_weight= user_t_weight, c_weight=user_c_weight, T=100)
        
        if local_path:
           print(f"\nLocal Search Recommended Path: {' -> '.join(local_path)}")
           print(f"Total Optimized Cost: {local_score}")
           
           t_count = sum(1 for n in local_path[1:-1] if n in INTERCHANGE_STATIONS)
           c_count = sum(1 for n in local_path[1:-1] if n in CROWDED_STATIONS)
           
           print(f"Path Stats: {t_count} Transfers | {c_count} Crowded Stations")
        
     
           print("\n[AI Logic Analysis]")
           if "Hougang" in local_path:
              print(f"- AI detected disruption at {u}-{v}.")
              print("- AI successfully rerouted via FUTURE CRL Line (Hougang) to avoid the breakage.")
           elif "Expo" in local_path and "Sungei Bedok" in local_path:
              print("- AI routed via DTL connection (Expo-Sungei Bedok) to bypass.")
        
           if c_count == 0:
              print("- AI successfully avoided all high-risk crowded stations.")
            
        else:
            print("No path found.")
            
        
        
        if sa_path:
           print(f"\nSA Recommended Path: {' -> '.join(sa_path)}")
           print(f"Total Optimized Cost: {sa_score}")
        
       
           t_count = sum(1 for n in sa_path[1:-1] if n in INTERCHANGE_STATIONS)
           c_count = sum(1 for n in sa_path[1:-1] if n in CROWDED_STATIONS)
           
           print(f"Path Stats: {t_count} Transfers | {c_count} Crowded Stations")
        
     
           print("\n[AI Logic Analysis]")
           if "Hougang" in sa_path:
              print(f"- AI detected disruption at {u}-{v}.")
              print("- AI successfully rerouted via FUTURE CRL Line (Hougang) to avoid the breakage.")
           elif "Expo" in sa_path and "Sungei Bedok" in sa_path:
              print("- AI routed via DTL connection (Expo-Sungei Bedok) to bypass.")
        
           if c_count == 0:
              print("- AI successfully avoided all high-risk crowded stations.")
            
        else:
            print("No path found.")
        
        
        
    elif choice == "2":
  
        user_t_weight = DEFAULT_TRANSFER_PENALTY
        user_c_weight = 100
        
        
        # base line 
        w = build_edge_map(disrupted_graph)
        baseline_path = bfs_path(disrupted_graph, start_node, goal_node)
        baseline_cost = route_cost(baseline_path, w, user_t_weight, user_c_weight) if baseline_path else float("inf")
        print("\n=== Baseline BFS path ===")
        if baseline_path:
            print("Baseline Path:", " -> ".join(baseline_path))
            print("Baseline Cost:", baseline_cost)
        else:
                print("No baseline path found by BFS.")
                
                
                
                
        local_path, local_score = local_search_route(  disrupted_graph, start_node, goal_node, t_weight= user_t_weight, c_weight=user_c_weight)
        sa_path, sa_score = simulated_annealing_route(disrupted_graph, start_node, goal_node, t_weight= user_t_weight, c_weight=user_c_weight, T=100)
        
        if local_path:
           print(f"\nLocal Search Recommended Path: {' -> '.join(local_path)}")
           print(f"Total Optimized Cost: {local_score}")
           
           t_count = sum(1 for n in local_path[1:-1] if n in INTERCHANGE_STATIONS)
           c_count = sum(1 for n in local_path[1:-1] if n in CROWDED_STATIONS)
           
           print(f"Path Stats: {t_count} Transfers | {c_count} Crowded Stations")
        
     
           print("\n[AI Logic Analysis]")
           if "Hougang" in local_path:
              print(f"- AI detected disruption at {u}-{v}.")
              print("- AI successfully rerouted via FUTURE CRL Line (Hougang) to avoid the breakage.")
           elif "Expo" in local_path and "Sungei Bedok" in local_path:
              print("- AI routed via DTL connection (Expo-Sungei Bedok) to bypass.")
        
           if c_count == 0:
              print("- AI successfully avoided all high-risk crowded stations.")
            
        else:
            print("No path found.")
            
        
        
        if sa_path:
           print(f"\nSA Recommended Path: {' -> '.join(sa_path)}")
           print(f"Total Optimized Cost: {sa_score}")
        
       
           t_count = sum(1 for n in sa_path[1:-1] if n in INTERCHANGE_STATIONS)
           c_count = sum(1 for n in sa_path[1:-1] if n in CROWDED_STATIONS)
           
           print(f"Path Stats: {t_count} Transfers | {c_count} Crowded Stations")
        
     
           print("\n[AI Logic Analysis]")
           if "Hougang" in sa_path:
              print(f"- AI detected disruption at {u}-{v}.")
              print("- AI successfully rerouted via FUTURE CRL Line (Hougang) to avoid the breakage.")
           elif "Expo" in sa_path and "Sungei Bedok" in sa_path:
              print("- AI routed via DTL connection (Expo-Sungei Bedok) to bypass.")
        
           if c_count == 0:
              print("- AI successfully avoided all high-risk crowded stations.")
            
        else:
            print("No path found.")