import sys
import os
import tkinter as tk
import math
import time

# Inject parent directory to sys.path to resolve imports
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
if script_dir in sys.path:
    sys.path.remove(script_dir)
sys.path.insert(0, parent_dir)

from server.shared_state import nodes_data
from server.processor import analyze_node

class DashboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Emergency Network Monitor")
        self.root.geometry("850x850")
        self.root.configure(bg="#12121e")
        
        # Enable responsive resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(3, weight=1)
        
        # Colors
        self.bg_dark = "#12121e"
        self.bg_card = "#1e1e2f"
        self.bg_graph = "#0b0b14"
        self.border_card = "#2b2b40"
        self.text_primary = "#ffffff"
        self.text_secondary = "#a9b2c3"
        self.color_online = "#2ecc71"
        self.color_warning = "#f1c40f"
        self.color_failed = "#e74c3c"
        self.color_accent = "#3498db"
        
        # State tracking
        self.signal_history = {}
        self.MAX_HISTORY = 40
        self.card_widgets = {}
        self.topology_positions = {}
        self.packets = []
        self.server_pos = (0, 0)
        self.last_node_set = set()
        
        # UI Setup
        self.create_header()
        self.create_stats_bar()
        self.create_pipeline_view()
        self.create_nodes_container()
        
        # Run loops
        self.update_dashboard()
        self.animate_pipeline()

    def create_header(self):
        header_frame = tk.Frame(self.root, bg=self.bg_dark, pady=10, padx=20)
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.columnconfigure(0, weight=1)
        
        title_label = tk.Label(
            header_frame, text="🚨 SMART EMERGENCY NETWORK MONITOR", 
            font=("Segoe UI", 16, "bold"), fg=self.text_primary, bg=self.bg_dark
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        subtitle_label = tk.Label(
            header_frame, text="Real-time telemetry, distribution pipeline, and heartbeat status", 
            font=("Segoe UI", 10), fg=self.text_secondary, bg=self.bg_dark
        )
        subtitle_label.grid(row=1, column=0, sticky="w")
        
        divider = tk.Frame(self.root, bg=self.border_card, height=1)
        divider.grid(row=0, column=0, sticky="esw")

    def create_stats_bar(self):
        self.stats_frame = tk.Frame(self.root, bg=self.bg_dark, pady=10, padx=20)
        self.stats_frame.grid(row=1, column=0, sticky="ew")
        
        self.stat_card = tk.Frame(self.stats_frame, bg=self.bg_card, padx=15, pady=8, highlightbackground=self.border_card, highlightthickness=1)
        self.stat_card.pack(side="left", padx=(0, 15))
        
        tk.Label(self.stat_card, text="TOTAL ACTIVE NODES", font=("Segoe UI", 8, "bold"), fg=self.text_secondary, bg=self.bg_card).pack(anchor="w")
        self.active_count_label = tk.Label(self.stat_card, text="0", font=("Segoe UI", 20, "bold"), fg=self.color_accent, bg=self.bg_card)
        self.active_count_label.pack(anchor="w")
        
        self.health_card = tk.Frame(self.stats_frame, bg=self.bg_card, padx=15, pady=8, highlightbackground=self.border_card, highlightthickness=1)
        self.health_card.pack(side="left")
        
        tk.Label(self.health_card, text="SYSTEM STATUS", font=("Segoe UI", 8, "bold"), fg=self.text_secondary, bg=self.bg_card).pack(anchor="w")
        self.system_status_label = tk.Label(self.health_card, text="IDLE", font=("Segoe UI", 20, "bold"), fg=self.text_secondary, bg=self.bg_card)
        self.system_status_label.pack(anchor="w")

    def create_pipeline_view(self):
        self.pipeline_frame = tk.Frame(self.root, bg=self.bg_dark, padx=20, pady=5)
        self.pipeline_frame.grid(row=2, column=0, sticky="ew")
        
        tk.Label(self.pipeline_frame, text="NETWORK DISTRIBUTION PIPELINE", font=("Segoe UI", 9, "bold"), fg=self.text_secondary, bg=self.bg_dark).pack(anchor="w", pady=(0, 5))
        
        self.pipe_canvas = tk.Canvas(self.pipeline_frame, bg=self.bg_graph, highlightbackground=self.border_card, highlightthickness=1, height=180)
        self.pipe_canvas.pack(fill="x", expand=True)
        self.pipe_canvas.bind('<Configure>', self.draw_topology)

    def create_nodes_container(self):
        self.main_container = tk.Frame(self.root, bg=self.bg_dark, padx=20, pady=10)
        self.main_container.grid(row=3, column=0, sticky="nsew")
        self.root.rowconfigure(3, weight=1)
        
        self.canvas = tk.Canvas(self.main_container, bg=self.bg_dark, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.main_container, orient="vertical", command=self.canvas.yview)
        
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.bg_dark)
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        
        self.placeholder_label = tk.Label(self.scrollable_frame, text="Waiting for node connections...", font=("Segoe UI", 12), fg=self.text_secondary, bg=self.bg_dark, pady=60)
        self.placeholder_label.pack(fill="both", expand=True)

    def draw_topology(self, event=None):
        width = self.pipe_canvas.winfo_width()
        height = self.pipe_canvas.winfo_height()
        if width < 10 or height < 10:
            return
            
        self.pipe_canvas.delete("static")
        
        cx, cy = width / 2, height / 2
        self.server_pos = (cx, cy)
        
        # Draw server
        self.pipe_canvas.create_oval(cx-25, cy-25, cx+25, cy+25, fill=self.bg_card, outline=self.color_accent, width=2, tags="static")
        self.pipe_canvas.create_text(cx, cy, text="SERVER", fill=self.text_primary, font=("Segoe UI", 8, "bold"), tags="static")
        
        nodes = list(dict(nodes_data).keys())
        node_count = len(nodes)
        
        if node_count == 0:
            return
            
        radius = min(width, height) / 2.5
        angle_step = math.pi / (node_count + 1) if node_count > 1 else math.pi / 2
        
        self.topology_positions.clear()
        
        nodes.sort()
        for i, node_name in enumerate(nodes):
            # Distribute nodes in an arc around the bottom of the server
            angle = math.pi + (i + 1) * angle_step
            nx = cx + math.cos(angle) * radius * 1.5
            ny = cy - math.sin(angle) * radius * 0.8
            
            self.topology_positions[node_name] = (nx, ny)
            
            # Draw connecting line
            self.pipe_canvas.create_line(nx, ny, cx, cy, fill=self.border_card, dash=(4, 4), width=2, tags="static")
            
            # Draw node circle
            self.pipe_canvas.create_oval(nx-15, ny-15, nx+15, ny+15, fill=self.bg_card, outline=self.text_secondary, width=2, tags="static")
            self.pipe_canvas.create_text(nx, ny+25, text=node_name, fill=self.text_secondary, font=("Segoe UI", 8), tags="static")
            
        # Ensure packets are drawn above static elements
        self.pipe_canvas.tag_lower("static")

    def animate_pipeline(self):
        # Update packet positions
        to_remove = []
        speed = 4.0
        
        for packet in self.packets:
            pid = packet["id"]
            coords = self.pipe_canvas.coords(pid)
            if not coords:
                to_remove.append(packet)
                continue
                
            x, y = (coords[0] + coords[2]) / 2, (coords[1] + coords[3]) / 2
            tx, ty = packet["tx"], packet["ty"]
            
            dist = math.hypot(tx - x, ty - y)
            
            if dist < speed:
                self.pipe_canvas.delete(pid)
                to_remove.append(packet)
            else:
                dx = (tx - x) / dist * speed
                dy = (ty - y) / dist * speed
                self.pipe_canvas.move(pid, dx, dy)
                
        for packet in to_remove:
            if packet in self.packets:
                self.packets.remove(packet)
                
        self.root.after(30, self.animate_pipeline)

    def draw_heartbeat(self, canvas, history, color):
        canvas.delete("all")
        if not history:
            return
            
        w = int(canvas.winfo_width())
        h = int(canvas.winfo_height())
        if w < 10 or h < 10:
            # Try again later if canvas isn't mapped yet
            self.root.after(100, lambda: self.draw_heartbeat(canvas, history, color))
            return
            
        points = []
        step_x = w / (self.MAX_HISTORY - 1)
        
        for i, sig in enumerate(history):
            x = w - ((len(history) - 1 - i) * step_x)
            # Map signal 0-100 to y coordinate (inverted because y grows downwards)
            y = h - (sig / 100.0 * h)
            # Add padding so it doesn't clip bounds
            y = max(4, min(h-4, y))
            points.extend([x, y])
            
        if len(points) >= 4:
            canvas.create_line(points, fill=color, width=2, smooth=False, capstyle="round")

    def update_dashboard(self):
        nodes = dict(nodes_data)
        current_node_set = set(nodes.keys())
        
        if current_node_set != self.last_node_set:
            self.last_node_set = current_node_set
            self.draw_topology()
        
        if not nodes:
            self.active_count_label.config(text="0")
            self.system_status_label.config(text="IDLE", fg=self.text_secondary)
            self.placeholder_label.pack(fill="both", expand=True)
            
            for node_name in list(self.card_widgets.keys()):
                self.card_widgets[node_name].destroy()
                del self.card_widgets[node_name]
        else:
            self.placeholder_label.pack_forget()
            self.active_count_label.config(text=str(len(nodes)))
            
            has_failed = False
            has_warning = False
            
            current_nodes_in_gui = set(self.card_widgets.keys())
            
            for node_name in current_nodes_in_gui - current_node_set:
                self.card_widgets[node_name].destroy()
                del self.card_widgets[node_name]
            
            for node_name in sorted(nodes.keys()):
                data = nodes[node_name]
                analysis = analyze_node(data)
                status = analysis["status"]
                signal = analysis["signal"]
                bandwidth = data.get("bandwidth", 0)
                
                # History tracking
                if node_name not in self.signal_history:
                    self.signal_history[node_name] = []
                self.signal_history[node_name].append(signal)
                if len(self.signal_history[node_name]) > self.MAX_HISTORY:
                    self.signal_history[node_name].pop(0)
                
                if status == "FAILED":
                    has_failed = True
                elif status == "WARNING":
                    has_warning = True
                
                status_color = self.color_online if status == "ONLINE" else (self.color_warning if status == "WARNING" else self.color_failed)
                
                # Spawn animation packet
                if node_name in self.topology_positions:
                    nx, ny = self.topology_positions[node_name]
                    tx, ty = self.server_pos
                    pid = self.pipe_canvas.create_oval(nx-4, ny-4, nx+4, ny+4, fill=status_color, outline="")
                    self.packets.append({"id": pid, "tx": tx, "ty": ty})
                
                if node_name not in self.card_widgets:
                    card = tk.Frame(self.scrollable_frame, bg=self.bg_card, highlightbackground=self.border_card, highlightthickness=1, bd=0)
                    card.pack(fill="x", pady=5, ipady=4)
                    
                    stripe = tk.Frame(card, bg=status_color, width=6)
                    stripe.pack(side="left", fill="y")
                    
                    info_frame = tk.Frame(card, bg=self.bg_card, padx=15, pady=8)
                    info_frame.pack(side="left", fill="y")
                    
                    name_label = tk.Label(info_frame, text=node_name, font=("Segoe UI", 12, "bold"), fg=self.text_primary, bg=self.bg_card)
                    name_label.grid(row=0, column=0, sticky="w")
                    
                    signal_label = tk.Label(info_frame, text=f"Signal: {signal}%", font=("Segoe UI", 10), fg=self.text_secondary, bg=self.bg_card)
                    signal_label.grid(row=1, column=0, sticky="w", pady=(4, 0))
                    
                    bw_label = tk.Label(info_frame, text=f"Bandwidth: {bandwidth} Mbps", font=("Segoe UI", 10), fg=self.text_secondary, bg=self.bg_card)
                    bw_label.grid(row=2, column=0, sticky="w")
                    
                    # Heartbeat Graph Canvas
                    graph_frame = tk.Frame(card, bg=self.bg_card, padx=10, pady=10)
                    graph_frame.pack(side="left", fill="both", expand=True)
                    
                    tk.Label(graph_frame, text="HEARTBEAT", font=("Segoe UI", 7, "bold"), fg=self.text_secondary, bg=self.bg_card).pack(anchor="w")
                    graph_canvas = tk.Canvas(graph_frame, bg=self.bg_graph, height=50, highlightbackground=self.border_card, highlightthickness=1)
                    graph_canvas.pack(fill="both", expand=True)
                    
                    status_badge = tk.Frame(card, bg=self.bg_card, padx=20)
                    status_badge.pack(side="right", fill="y")
                    
                    status_text = tk.Label(status_badge, text=status, font=("Segoe UI", 10, "bold"), fg=status_color, bg=self.bg_card)
                    status_text.pack(expand=True)
                    
                    self.card_widgets[node_name] = card
                    card.stripe = stripe
                    card.name_label = name_label
                    card.signal_label = signal_label
                    card.bw_label = bw_label
                    card.status_text = status_text
                    card.graph_canvas = graph_canvas
                else:
                    card = self.card_widgets[node_name]
                    card.stripe.config(bg=status_color)
                    card.signal_label.config(text=f"Signal: {signal}%")
                    card.bw_label.config(text=f"Bandwidth: {bandwidth} Mbps")
                    card.status_text.config(text=status, fg=status_color)
                
                # Draw the updated heartbeat graph
                self.draw_heartbeat(self.card_widgets[node_name].graph_canvas, self.signal_history[node_name], status_color)
            
            if has_failed:
                self.system_status_label.config(text="WARNING", fg=self.color_failed)
            elif has_warning:
                self.system_status_label.config(text="ATTENTION", fg=self.color_warning)
            else:
                self.system_status_label.config(text="HEALTHY", fg=self.color_online)
                
        self.root.after(1000, self.update_dashboard)

def main():
    root = tk.Tk()
    app = DashboardApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()