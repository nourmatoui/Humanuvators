import osmnx as ox
import networkx as nx
import folium

print("Downloading Tunis map...")
G = ox.graph_from_point((36.8093, 10.1345), dist=3000, network_type='drive')

start_coords = (36.8093, 10.1345)
hospital_coords = (36.8065, 10.1545)

start_node = ox.distance.nearest_nodes(G, start_coords[1], start_coords[0])
goal_node = ox.distance.nearest_nodes(G, hospital_coords[1], hospital_coords[0])

for u, v, key, data in G.edges(keys=True, data=True):
    length = data.get('length', 1)
    highway = data.get('highway', '')
    if isinstance(highway, list):
        highway = highway[0]
    penalty = 3.0 if highway in ['residential', 'living_street'] else 1.0
    G[u][v][key]['ems_weight'] = length * penalty

print("Calculating optimized route...")
route = nx.shortest_path(G, start_node, goal_node, weight='ems_weight')

route_coords = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in route]

m = folium.Map(location=[36.8093, 10.1345], zoom_start=14)

folium.PolyLine(route_coords, color='red', weight=5, tooltip='EMS Route').add_to(m)

folium.Marker(route_coords[0], tooltip='Start (Bardo)',
              icon=folium.Icon(color='green')).add_to(m)

folium.Marker(route_coords[-1], tooltip='Charles Nicolle Hospital',
              icon=folium.Icon(color='red')).add_to(m)

m.save('route.html')
print("Done! Open route.html in your browser.")