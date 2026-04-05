import osmnx as ox
import networkx as nx
import folium

ALL_HOSPITALS = [
    {"name": "Charles Nicolle",      "coords": (36.8065, 10.1545), "has_specialty": True,  "er_occupancy": 0.8},
    {"name": "Rabta Hospital",        "coords": (36.8015, 10.1495), "has_specialty": True,  "er_occupancy": 0.3},
    {"name": "Aziza Othmana",         "coords": (36.8190, 10.1658), "has_specialty": True,  "er_occupancy": 0.5},
    {"name": "Mongi Slim (La Marsa)", "coords": (36.8887, 10.3236), "has_specialty": True,  "er_occupancy": 0.4},
    {"name": "Local Clinic Ariana",   "coords": (36.8625, 10.1956), "has_specialty": False, "er_occupancy": 0.2},
    {"name": "Local Clinic Bardo",    "coords": (36.8120, 10.1400), "has_specialty": False, "er_occupancy": 0.1},
]

class HospitalSelector:
    def __init__(self, criticality_level):
        self.criticality = criticality_level
        if self.criticality >= 4:
            self.weights = {"time": 0.5, "capability": 0.4, "availability": 0.1}
        else:
            self.weights = {"time": 0.3, "capability": 0.2, "availability": 0.5}

    def select_best(self, hospitals):
        for h in hospitals:
            cap_score    = 100 if h['has_specialty'] else 20
            avail_score  = (1 - h['er_occupancy']) * 100
            time_penalty = h['travel_time'] * 2

            h['final_score'] = (cap_score   * self.weights['capability']) + \
                               (avail_score * self.weights['availability']) - \
                               (time_penalty * self.weights['time'])

        ranked = sorted(hospitals, key=lambda x: x['final_score'], reverse=True)

        print("\n--- Hospital Rankings ---")
        for h in ranked:
            print(f"  {h['name']}: score={h['final_score']:.1f}, travel={h['travel_time']:.1f} min")

        return ranked[0]

def precompute_weights(graph):
    for u, v, key, data in graph.edges(keys=True, data=True):
        length  = data.get('length', 1)
        highway = data.get('highway', '')
        if isinstance(highway, list):
            highway = highway[0]
        penalty = 3.0 if highway in ['residential', 'living_street'] else 1.0
        graph[u][v][key]['ems_weight'] = length * penalty

def get_travel_time(graph, start_node, end_node):
    try:
        route  = nx.shortest_path(graph, start_node, end_node, weight='ems_weight')
        length = sum(
            graph[route[i]][route[i+1]][0].get('length', 0)
            for i in range(len(route) - 1)
        )
        return (length / 1000) / 40 * 60
    except nx.NetworkXNoPath:
        return float('inf')

def get_ems_route(graph, start_node, end_node):
    return nx.shortest_path(graph, start_node, end_node, weight='ems_weight')

if __name__ == "__main__":
    print("--- HUMANOVATORS EMS SYSTEM STARTING ---")

    criticality      = 5
    citizen_location = (36.8781, 10.3247)

    print("Loading map data...")
    G = ox.graph_from_point(citizen_location, dist=10000, network_type='drive')
    precompute_weights(G)

    citizen_node = ox.distance.nearest_nodes(G, citizen_location[1], citizen_location[0])

    print("Calculating travel times to all hospitals...")
    reachable_hospitals = []
    for h in ALL_HOSPITALS:
        h_node      = ox.distance.nearest_nodes(G, h['coords'][1], h['coords'][0])
        travel_time = get_travel_time(G, citizen_node, h_node)
        if travel_time < float('inf'):
            h['travel_time'] = travel_time
            h['node']        = h_node
            reachable_hospitals.append(h)
        else:
            print(f"  {h['name']} is unreachable from current location (outside map area)")

    if not reachable_hospitals:
        print("No hospitals reachable! Try increasing dist.")
        exit()

    selector      = HospitalSelector(criticality)
    best_hospital = selector.select_best(reachable_hospitals)
    print(f"\nDecision: Sending ambulance to → {best_hospital['name']}")

    route        = get_ems_route(G, citizen_node, best_hospital['node'])
    route_coords = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in route]

    m = folium.Map(location=list(citizen_location), zoom_start=13)

    folium.PolyLine(route_coords, color='red', weight=5, tooltip='EMS Route').add_to(m)

    folium.Marker(route_coords[0],
                  tooltip='Incident Location',
                  icon=folium.Icon(color='green')).add_to(m)

    folium.Marker(route_coords[-1],
                  tooltip=f'Best Hospital: {best_hospital["name"]}',
                  icon=folium.Icon(color='red')).add_to(m)

    for h in reachable_hospitals:
        if h['name'] != best_hospital['name']:
            folium.Marker(list(h['coords']),
                          tooltip=f"{h['name']} (score: {h['final_score']:.1f})",
                          icon=folium.Icon(color='blue')).add_to(m)

    m.save('ems_route.html')
    print("Done! Open ems_route.html in your browser.")