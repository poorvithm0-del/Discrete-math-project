import heapq
from Ishan_network import BASELINE, OFFICE, DISCONNECTED

# ==========================================
# ALGORITHM: DIJKSTRA'S SHORTEST PATH
# ==========================================
def find_shortest_path(graph, start, end):
    """
    Find the cheapest route from `start` to `end`.

    Returns (path, total_cost)
      path       : list of computers from start to end
                   (empty list [] if no route exists)
      total_cost : sum of cable costs (float('inf') if no route exists)
    """
    if start not in graph:
        raise ValueError(f"Start computer '{start}' is not in the network")
    if end not in graph:
        raise ValueError(f"Destination computer '{end}' is not in the network")

    # Initialize distances to infinity, and start node to 0
    distances = {node: float('inf') for node in graph}
    distances[start] = 0

    # Priority queue to hold (current_cost, current_node)
    pq = [(0, start)]

    # Keep track of paths
    previous_nodes = {node: None for node in graph}

    while pq:
        current_distance, current_node = heapq.heappop(pq)

        # If we reached the destination, we can stop
        if current_node == end:
            break

        # If we found a longer path than already recorded, skip it
        if current_distance > distances[current_node]:
            continue

        # Check all neighbors and their cable costs
        for neighbor, weight in graph[current_node].items():
            distance = current_distance + weight

            # If this new path is cheaper, update it
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous_nodes[neighbor] = current_node
                heapq.heappush(pq, (distance, neighbor))

    # No route exists (destination was never reached)
    if distances[end] == float('inf'):
        return [], float('inf')

    # Trace the path backwards from destination to source
    path = []
    current = end
    while current is not None:
        path.append(current)
        current = previous_nodes[current]

    # Reverse it so it reads from Start -> End
    path.reverse()

    return path, distances[end]

# ==========================================
# TEST BLOCK
# ==========================================
if __name__ == "__main__":
    print("--- POORVITH's DIJKSTRA TEST ---")

    # Test 1: Using Ishan's Baseline Network
    start_1 = 'A'
    end_1 = 'E'
    route_1, cost_1 = find_shortest_path(BASELINE, start_1, end_1)

    print(f"\nFinding path from {start_1} to {end_1} in BASELINE network...")
    print(f"Shortest Route: {' -> '.join(route_1)}")
    print(f"Total Path Cost: {cost_1}")  # Expected result: 10

    # Test 2: Using Ishan's larger Office Network
    start_2 = 'A'
    end_2 = 'H'
    route_2, cost_2 = find_shortest_path(OFFICE, start_2, end_2)

    print(f"\nFinding path from {start_2} to {end_2} in OFFICE network...")
    print(f"Shortest Route: {' -> '.join(route_2)}")
    print(f"Total Path Cost: {cost_2}")  # Expected result: 20

    # Test 3: Unreachable computer (disconnected network)
    route_3, cost_3 = find_shortest_path(DISCONNECTED, 'A', 'C')

    print("\nFinding path from A to C in DISCONNECTED network...")
    if route_3:
        print(f"Shortest Route: {' -> '.join(route_3)}")
    else:
        print("No route exists.")
    print(f"Total Path Cost: {cost_3}")  # Expected result: inf

    # Test 4: Same start and end
    route_4, cost_4 = find_shortest_path(BASELINE, 'B', 'B')
    print(f"\nFinding path from B to B: {' -> '.join(route_4)} | Cost: {cost_4}")  # Expected: B | 0
