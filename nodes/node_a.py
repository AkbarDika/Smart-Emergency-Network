import sys
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
if script_dir in sys.path:
    sys.path.remove(script_dir)
sys.path.insert(0, parent_dir)

from nodes.node_base import Node

node = Node("NODE_A")
node.send_data()