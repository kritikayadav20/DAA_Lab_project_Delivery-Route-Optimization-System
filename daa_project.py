import tkinter as tk
from tkinter import messagebox


def route_distance(route, dist):
    total = 0
    for i in range(len(route) - 1):
        total += dist[route[i]][route[i + 1]]
    total += dist[route[-1]][route[0]]  
    return total
def greedy_route(dist):
    n = len(dist)
    visited = [False] * n
    route = [0]
    visited[0] = True
    total = 0

    for _ in range(n - 1):
        last = route[-1]
        nearest = -1
        nearest_dist = float('inf')
        for j in range(n):
            if not visited[j] and 0 < dist[last][j] < nearest_dist:
                nearest = j
                nearest_dist = dist[last][j]
        route.append(nearest)
        visited[nearest] = True
        total += nearest_dist

    total += dist[route[-1]][0]
    route.append(0)
    return route, total


def parse_distance_matrix(text_value):
    lines = [line.strip() for line in text_value.strip().splitlines() if line.strip()]
    if not lines:
        raise ValueError("Distance matrix is empty")

    matrix = []
    for line in lines:
        # Allow space or comma separated values
        parts = [p for p in line.replace(',', ' ').split() if p]
        row = [float(p) for p in parts]
        matrix.append(row)

    n = len(matrix)
    for row in matrix:
        if len(row) != n:
            raise ValueError("Distance matrix must be square (n x n)")

    # Convert to ints if all values are integers, else keep as floats
    all_ints = all(abs(x - int(x)) < 1e-9 for r in matrix for x in r)
    if all_ints:
        matrix = [[int(x) for x in r] for r in matrix]
    return matrix


def build_default_matrix_text():
    default_matrix = [
        [0, 2, 9, 10],
        [1, 0, 6, 4],
        [15, 7, 0, 8],
        [6, 3, 12, 0],
    ]
    return "\n".join(" ".join(str(v) for v in row) for row in default_matrix)


def main():
    root = tk.Tk()
    root.title("Delivery Route Optimization (Greedy)")
    root.configure(bg="#0d1117")
    try:
        root.state('zoomed')  # Maximize on Windows
    except Exception:
        pass

    # Fullscreen toggle
    is_fullscreen = {"value": False}
    def toggle_fullscreen(event=None):
        is_fullscreen["value"] = not is_fullscreen["value"]
        root.attributes("-fullscreen", is_fullscreen["value"])
    def end_fullscreen(event=None):
        is_fullscreen["value"] = False
        root.attributes("-fullscreen", False)
    root.bind("<F11>", toggle_fullscreen)
    root.bind("<Escape>", end_fullscreen)

    # Header
    header = tk.Label(root, text="Delivery Route Optimization System", font=("Segoe UI", 24, "bold"), bg="#0d1117", fg="#58a6ff")
    header.pack(pady=(10, 6))

    # Instructions
    instructions = tk.Label(
        root,
        text=(
            "Enter a square distance matrix (space or comma separated).\n"
            "Click 'Compute Route' to run greedy optimization."
        ),
        justify="left",
        bg="#0d1117",
        fg="#c9d1d9",
    )
    instructions.pack()

    # Text area for matrix
    text_frame = tk.Frame(root, bg="#0d1117")
    text_frame.pack(padx=10, pady=8, fill="both", expand=True)

    text_widget = tk.Text(text_frame, height=10, width=64, font=("Consolas", 14), bg="#161b22", fg="#e6edf3", insertbackground="#e6edf3")
    text_widget.pack(side="left", fill="both", expand=True)
    text_widget.insert("1.0", build_default_matrix_text())

    scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview, bg="#0d1117")
    scrollbar.pack(side="right", fill="y")
    text_widget.config(yscrollcommand=scrollbar.set)

    # Result labels
    result_route_var = tk.StringVar(value="Greedy Route: -")
    result_cost_var = tk.StringVar(value="Total Distance: -")

    result_route_label = tk.Label(root, textvariable=result_route_var, font=("Segoe UI", 16, "bold"), bg="#0d1117", fg="#a5d6ff")
    result_cost_label = tk.Label(root, textvariable=result_cost_var, font=("Segoe UI", 16, "bold"), bg="#0d1117", fg="#7ee787")

    result_route_label.pack(pady=(6, 0))
    result_cost_label.pack(pady=(2, 10))

    # Visualization canvas
    canvas = tk.Canvas(root, bg="#0b1220", highlightthickness=0)
    canvas.pack(padx=10, pady=(6, 10), fill="both", expand=True)

    node_palette = [
        "#ff6b6b", "#ffd166", "#06d6a0", "#4cc9f0", "#c77dff",
        "#f72585", "#b8f2e6", "#ffe66d", "#90be6d", "#577590",
    ]

    # Keep last result for redraw on resize
    last_result = {"dist": None, "route": None}

    def draw_route_on_canvas(dist, route):
        canvas.delete("all")
        if not route or len(route) < 2:
            return

        n = len(dist)
        w = max(canvas.winfo_width(), 200)
        h = max(canvas.winfo_height(), 200)
        cx, cy = w / 2, h / 2
        radius = 0.35 * min(w, h)

        # Compute circular positions
        import math
        positions = []
        for i in range(n):
            angle = 2 * math.pi * i / n - math.pi / 2
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            positions.append((x, y))

        # Draw edges in route order
        for idx in range(len(route) - 1):
            a = route[idx]
            b = route[idx + 1]
            x1, y1 = positions[a]
            x2, y2 = positions[b]
            # Edge color varies slightly
            edge_colors = ["#58a6ff", "#34d399", "#f59e0b", "#ef4444", "#a855f7"]
            canvas.create_line(x1, y1, x2, y2, fill=edge_colors[idx % len(edge_colors)], width=3)

        # Draw nodes
        for i, (x, y) in enumerate(positions):
            r = 14
            fill = node_palette[i % len(node_palette)]
            outline = "#0d1117"
            canvas.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=outline, width=2)
            text_color = "#0b1220"
            canvas.create_text(x, y, text=str(i), fill=text_color, font=("Segoe UI", 12, "bold"))

        # Highlight start node (0) with a ring
        sx, sy = positions[0]
        canvas.create_oval(sx - 20, sy - 20, sx + 20, sy + 20, outline="#22d3ee", width=2, dash=(4, 2))

    def on_compute():
        try:
            dist = parse_distance_matrix(text_widget.get("1.0", "end"))
            route, cost = greedy_route(dist)
            result_route_var.set(f"Greedy Route (by index): {route}")
            result_cost_var.set(f"Total Distance: {cost}")
            last_result["dist"], last_result["route"] = dist, route
            draw_route_on_canvas(dist, route)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def on_resize(event):
        if last_result["dist"] is not None and last_result["route"] is not None:
            draw_route_on_canvas(last_result["dist"], last_result["route"])
    canvas.bind("<Configure>", on_resize)

    # Buttons
    btn_frame = tk.Frame(root, bg="#0d1117")
    btn_frame.pack(pady=(0, 10))

    compute_btn = tk.Button(
        btn_frame,
        text="Compute Route",
        command=on_compute,
        bg="#238636",
        fg="#ffffff",
        activebackground="#2ea043",
        activeforeground="#ffffff",
        font=("Segoe UI", 14, "bold"),
        padx=14,
        pady=6,
    )
    compute_btn.pack(side="left", padx=10, pady=4)

    root.mainloop()


if __name__ == "__main__":
    main()