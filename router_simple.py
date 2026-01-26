# coding: utf-8
__author__ = 'Roman Solovyev: https://github.com/ZFTurbo (patched)'

from utils import *
import networkx as nx
import numpy as np
import argparse
import time


def get_ranges_for_net_simple(net_data):
    max_x = -10**9
    min_x = 10**9
    max_y = -10**9
    min_y = 10**9

    for points in net_data:
        z1, x1, y1 = points[0]
        max_x = max(max_x, x1)
        min_x = min(min_x, x1)
        max_y = max(max_y, y1)
        min_y = min(min_y, y1)

    w = max_x - min_x + 1
    h = max_y - min_y + 1
    return min_x, min_y, max_x, max_y, w, h


def get_weight_from_value(val):
    return 11 - val


def find_solution_with_networkx(net):
    global matrix, data_cap, data_net

    min_x, min_y, max_x, max_y, w, h = get_ranges_for_net_simple(data_net[net])
    submatrix = matrix[:, min_y:max_y + 1, min_x:max_x + 1].copy()

    id_to_index_map = {}
    index_to_id_map = {}
    G = nx.Graph()

    node_id = 0
    for z in range(submatrix.shape[0]):
        for y in range(submatrix.shape[1]):
            for x in range(submatrix.shape[2]):
                node_id += 1
                G.add_node(node_id, terminal=False)
                id_to_index_map[(z, y, x)] = node_id
                index_to_id_map[node_id] = (z, y, x)

    # ✅ FIX: allow BOTH X and Y moves on every layer
    for z in range(submatrix.shape[0]):
        for y in range(submatrix.shape[1]):
            for x in range(submatrix.shape[2] - 1):
                wgt = 10 + get_weight_from_value(submatrix[z, y, x]) + get_weight_from_value(submatrix[z, y, x + 1])
                G.add_edge(id_to_index_map[(z, y, x)], id_to_index_map[(z, y, x + 1)], weight=wgt)

        for y in range(submatrix.shape[1] - 1):
            for x in range(submatrix.shape[2]):
                wgt = 10 + get_weight_from_value(submatrix[z, y, x]) + get_weight_from_value(submatrix[z, y + 1, x])
                G.add_edge(id_to_index_map[(z, y, x)], id_to_index_map[(z, y + 1, x)], weight=wgt)

    # Vias
    for z in range(submatrix.shape[0] - 1):
        for y in range(submatrix.shape[1]):
            for x in range(submatrix.shape[2]):
                G.add_edge(
                    id_to_index_map[(z, y, x)],
                    id_to_index_map[(z + 1, y, x)],
                    weight=40
                )

    terminal_nodes = []
    terminal_nodes_ret = []
    for points in data_net[net]:
        z1, x1, y1 = points[0]
        tid = id_to_index_map[(z1, y1 - min_y, x1 - min_x)]
        terminal_nodes.append(tid)
        terminal_nodes_ret.append((z1, y1 - min_y, x1 - min_x))
        G.nodes[tid]['terminal'] = True

    # ✅ Stable Steiner algorithm
    solution = nx.algorithms.approximation.steiner_tree(
        G, terminal_nodes, weight='weight', method="kou"
    )

    return list(solution.nodes()), list(solution.edges()), index_to_id_map, terminal_nodes_ret


def find_solution_for_net(net):
    global matrix, data_cap, data_net

    min_x, min_y, max_x, max_y, w, h = get_ranges_for_net_simple(data_net[net])
    submatrix = matrix[:, min_y:max_y + 1, min_x:max_x + 1].copy()

    nodes, edges, index_to_id_map, terminal_nodes = find_solution_with_networkx(net)
    update_capacity_matrix = np.zeros_like(submatrix)

    s1 = f"{net}\n(\n"

    if len(edges) == 0:
        tn = terminal_nodes[0]
        s1 += f"{min_x + tn[2]} {min_y + tn[1]} {tn[0]} {min_x + tn[2]} {min_y + tn[1]} {tn[0] + 1}\n"
    else:
        for u_id, v_id in edges:
            u = index_to_id_map[u_id]
            v = index_to_id_map[v_id]
            if v < u:
                u, v = v, u
            s1 += f"{min_x + u[2]} {min_y + u[1]} {u[0]} {min_x + v[2]} {min_y + v[1]} {v[0]}\n"
            update_capacity_matrix[u[0], u[1], u[2]] = 1
            update_capacity_matrix[v[0], v[1], v[2]] = 1

    s1 += ")\n"
    matrix[:, min_y:max_y + 1, min_x:max_x + 1] -= update_capacity_matrix
    return s1


def route_circuit(output_file):
    import tqdm
    global matrix, data_cap, data_net

    matrix = data_cap['cap'].astype(np.float32)
    out = open(output_file, 'w')

    nets = list(data_net.keys())
    areas = []
    dim_by_net = {}

    for net in nets:
        min_x, min_y, max_x, max_y, w, h = get_ranges_for_net_simple(data_net[net])
        areas.append(w * h if w * h > 1 else 10**9)
        dim_by_net[net] = (w, h)

    print('Sort nets by area...')
    nets = [n for n, _ in sorted(zip(nets, areas), key=lambda x: x[1], reverse=True)]

    bar = tqdm.tqdm(nets)
    for net in bar:
        bar.set_postfix({'net': net, 'size': dim_by_net[net]})
        out.write(find_solution_for_net(net))

    out.close()


if __name__ == '__main__':
    start_time = time.time()

    parser = argparse.ArgumentParser()
    parser.add_argument("-cap", required=True)
    parser.add_argument("-net", required=True)
    parser.add_argument("-output", required=True)
    args = parser.parse_args()

    print(f"Read cap: {args.cap}")
    data_cap = read_cap(args.cap)
    print(f"Read net: {args.net}")
    data_net = read_net(args.net)

    print(f"Number of nets: {len(data_net)} Field size: {data_cap['nLayers']}x{data_cap['xSize']}x{data_cap['ySize']}")
    route_circuit(args.output)

    print(f"Overall time: {time.time() - start_time:.2f} sec")
