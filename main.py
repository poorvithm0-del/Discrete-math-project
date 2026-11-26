"""Network Topology & Routing - Sharath's interface module.

Keep this file in the same folder as:
    Ishan_network.py
    poorvith__dijkstra.py
    rakshith_mst_kruskal.py

Install visualization dependencies with:
    python3 -m pip install networkx matplotlib
"""

from math import isinf

from Ishan_network import BASELINE, SAMPLE_2, OFFICE, DISCONNECTED, validate_graph
from poorvith_dijkstra import find_shortest_path
from rakshith_mst_kruskal import kruskal_mst

NETWORKS = {
    "1": ("Baseline network", BASELINE),
    "2": ("Sample network 2", SAMPLE_2),
    "3": ("Office network", OFFICE),
    "4": ("Disconnected network", DISCONNECTED),
}


def choose_network():
    """Ask the user which predefined network to analyse."""
    print("\n===== SELECT NETWORK =====")
    for key, (name, graph) in NETWORKS.items():
        print(f"{key}. {name} ({len(graph)} computers)")

    while True:
        choice = input("Choose a network (1-4): ").strip()
        if choice in NETWORKS:
            name, graph = NETWORKS[choice]
            validate_graph(graph)
            print(f"\nSelected: {name}")
            return graph
        print("Invalid choice. Please enter a number from 1 to 4.")


def read_computer(graph, prompt):
    """Read and validate a computer label from the selected graph."""
    while True:
        computer = input(prompt).strip().upper()
        if computer in graph:
            return computer
        print("Computer not found. Available computers:", ", ".join(graph))


def show_shortest_path(graph):
    """Run Poorvith's Dijkstra function and display its result."""
    print("\n===== DIJKSTRA: SHORTEST PATH =====")
    start = read_computer(graph, "Enter starting computer: ")
    end = read_computer(graph, "Enter destination computer: ")

    path, total_cost = find_shortest_path(graph, start, end)

    if isinf(total_cost) or not path:
        print(f"No route exists from {start} to {end}.")
        return None

    print("\nShortest route:", " -> ".join(path))
    print("Total path cost:", total_cost)
    return path


def show_mst(graph):
    """Run Rakshith's Kruskal function and display its result."""
    print("\n===== KRUSKAL: MINIMUM SPANNING TREE =====")
    mst_edges, total_cost, is_connected = kruskal_mst(graph)

    if not mst_edges:
        print("No cables are available to connect the computers.")
    else:
        print("Selected cables:")
        for u, v, cost in mst_edges:
            print(f"  {u} -- {v}  (cost {cost})")

    print("Total cabling cost:", total_cost)
    if is_connected:
        print("Network status: All computers are connected.")
    else:
        print("Network status: DISCONNECTED. This is a minimum spanning forest, not a complete MST.")

    return mst_edges


def visualize_network(graph, highlighted_edges=None, title="Network topology", highlight_color="red"):
    """Draw the network and highlight the selected path or MST edges."""
    try:
        import matplotlib.pyplot as plt
        import networkx as nx
    except ImportError:
        print("Visualization packages are missing.")
        print("Install them using: python3 -m pip install networkx matplotlib")
        return

    highlighted_edges = highlighted_edges or []
    graph_for_drawing = nx.Graph()
    graph_for_drawing.add_nodes_from(graph.keys())

    for u, neighbours in graph.items():
        for v, cost in neighbours.items():
            graph_for_drawing.add_edge(u, v, weight=cost)

    positions = nx.spring_layout(graph_for_drawing, seed=42)
    highlighted = {frozenset(edge[:2]) for edge in highlighted_edges}
    ordinary_edges = []
    special_edges = []

    for u, v in graph_for_drawing.edges():
        if frozenset((u, v)) in highlighted:
            special_edges.append((u, v))
        else:
            ordinary_edges.append((u, v))

    plt.figure(figsize=(9, 6))
    nx.draw_networkx_nodes(graph_for_drawing, positions, node_size=1000)
    nx.draw_networkx_labels(graph_for_drawing, positions, font_size=12, font_weight="bold")
    nx.draw_networkx_edges(graph_for_drawing, positions, edgelist=ordinary_edges, width=1.8, edge_color="gray")
    nx.draw_networkx_edges(graph_for_drawing, positions, edgelist=special_edges, width=3.5, edge_color=highlight_color)

    edge_labels = nx.get_edge_attributes(graph_for_drawing, "weight")
    nx.draw_networkx_edge_labels(graph_for_drawing, positions, edge_labels=edge_labels)

    plt.title(f"{title} (highlighted edges in {highlight_color})")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


def main():
    """Main menu: connect the user's choices to the two algorithms."""
    print("========================================")
    print("       COMPUTER NETWORK ANALYSER")
    print("========================================")

    graph = choose_network()

    while True:
        print("\n============== MAIN MENU ==============")
        print("1. Find shortest path (Dijkstra)")
        print("2. Find minimum cabling cost (Kruskal MST)")
        print("3. Visualize network")
        print("4. Change network")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            show_shortest_path(graph)

        elif choice == "2":
            show_mst(graph)

        elif choice == "3":
            print("\n1. Highlight a shortest path")
            print("2. Highlight the minimum spanning tree")
            visual_choice = input("Choose visualization (1-2): ").strip()

            if visual_choice == "1":
                start = read_computer(graph, "Enter starting computer: ")
                end = read_computer(graph, "Enter destination computer: ")
                path, cost = find_shortest_path(graph, start, end)
                if isinf(cost) or not path:
                    print(f"No route exists from {start} to {end}; nothing to highlight.")
                else:
                    path_edges = list(zip(path, path[1:]))
                    print("Shortest route:", " -> ".join(path), "| Cost:", cost)
                    visualize_network(graph, path_edges, f"Shortest path: {start} to {end}", highlight_color="red")

            elif visual_choice == "2":
                mst_edges, total_cost, connected = kruskal_mst(graph)
                print("MST/forest total cost:", total_cost)
                if not connected:
                    print("Warning: network is disconnected; displaying its minimum spanning forest.")
                visualize_network(graph, mst_edges, "Minimum spanning tree / forest", highlight_color="green")
            else:
                print("Invalid visualization choice.")

        elif choice == "4":
            graph = choose_network()

        elif choice == "5":
            print("Thank you for using the Computer Network Analyser!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
