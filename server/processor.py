from concurrent.futures import ThreadPoolExecutor
from server.shared_state import nodes_data

def analyze_node(data):

    signal = data["signal"]

    if signal < 30:
        status = "FAILED"
    elif signal < 60:
        status = "WARNING"
    else:
        status = "ONLINE"

    return {
        "node": data["node"],
        "signal": signal,
        "status": status
    }


def process_all_nodes():

    with ThreadPoolExecutor() as executor:
        results = executor.map(analyze_node, nodes_data.values())

    return list(results)