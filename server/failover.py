from server.shared_state import nodes_data

def get_best_node():

    best = None
    best_signal = -1

    for node in nodes_data.values():
        if node["signal"] > best_signal:
            best_signal = node["signal"]
            best = node

    return best