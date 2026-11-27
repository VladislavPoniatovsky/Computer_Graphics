import tkinter as tk
from tkinter import messagebox, ttk


def step_by_step(x1: int, y1: int, x2: int, y2: int) -> list[tuple[int, int]]:
    if x1 == x2 and y1 == y2:
        return [(x1, y1)]
    if abs(x2 - x1) >= abs(y2 - y1):
        if x1 > x2:
            x1, y1, x2, y2 = x2, y2, x1, y1
        k = (y2 - y1) / (x2 - x1)
        b = y1 - k * x1
        return [(x, round(k * x + b)) for x in range(x1, x2 + 1)]
    if y1 > y2:
        x1, y1, x2, y2 = x2, y2, x1, y1
    inv_k = (x2 - x1) / (y2 - y1)
    b = x1 - inv_k * y1
    return [(round(inv_k * y + b), y) for y in range(y1, y2 + 1)]


def dda_line(x1: int, y1: int, x2: int, y2: int) -> list[tuple[int, int]]:
    dx, dy = x2 - x1, y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return [(x1, y1)]
    x_inc, y_inc = dx / steps, dy / steps
    x, y = float(x1), float(y1)
    pts = []
    for _ in range(steps + 1):
        pts.append((round(x), round(y)))
        x += x_inc
        y += y_inc
    return pts


def bresenham_line(x1: int, y1: int, x2: int, y2: int) -> list[tuple[int, int]]:
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    sx = 1 if x2 >= x1 else -1
    sy = 1 if y2 >= y1 else -1
    x, y = x1, y1
    pts = []

    if dx >= dy:
        err = 2 * dy - dx
        for _ in range(dx + 1):
            pts.append((x, y))
            if err >= 0:
                y += sy
                err += 2 * (dy - dx)
            else:
                err += 2 * dy
            x += sx
    else:
        err = 2 * dx - dy
        for _ in range(dy + 1):
            pts.append((x, y))
            if err >= 0:
                x += sx
                err += 2 * (dx - dy)
            else:
                err += 2 * dx
            y += sy
    return pts


def bresenham_circle(x0: int, y0: int, r: int) -> list[tuple[int, int]]:
    if r < 0:
        raise ValueError("Радиус должен быть неотрицательным.")
    pts = set()

    def add_octants(cx: int, cy: int):
        for px, py in (
            (cx, cy), (cx, -cy), (-cx, cy), (-cx, -cy),
            (cy, cx), (cy, -cx), (-cy, cx), (-cy, -cx),
        ):
            pts.add((x0 + px, y0 + py))

    x, y = 0, r
    err = 3 - 2 * r
    add_octants(x, y)
    while x < y:
        if err >= 0:
            err += 4 * (x - y) + 10
            x += 1
            y -= 1
        else:
            err += 4 * x + 6
            x += 1
        add_octants(x, y)
    return list(pts)


ALGORITHMS = {
    "Пошаговый алгоритм": step_by_step,
    "Алгоритм ЦДА": dda_line,
    "Брезенхем (отрезок)": bresenham_line,
    "Брезенхем (окружность: R = |X2-X1|)": lambda x1, y1, x2, y2: bresenham_circle(x1, y1, abs(x2 - x1)),
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Растеризация")
        self.resizable(False, False)

        self.cell = 24
        self.width = 744
        self.height = 504

        top = ttk.Frame(self, padding=8)
        top.pack(fill=tk.X)

        self.alg_var = tk.StringVar(value="Брезенхем (отрезок)")
        ttk.Combobox(top, textvariable=self.alg_var, values=list(ALGORITHMS), state="readonly", width=32).pack(side=tk.LEFT, padx=(0, 8))

        self.x1 = tk.Entry(top, width=5)
        self.y1 = tk.Entry(top, width=5)
        self.x2 = tk.Entry(top, width=5)
        self.y2 = tk.Entry(top, width=5)
        self.x1.insert(0, "-5")
        self.y1.insert(0, "-2")
        self.x2.insert(0, "7")
        self.y2.insert(0, "4")

        for lbl, ent in (("X1:", self.x1), ("Y1:", self.y1), ("X2:", self.x2), ("Y2:", self.y2)):
            ttk.Label(top, text=lbl).pack(side=tk.LEFT)
            ent.pack(side=tk.LEFT, padx=(1, 5))

        ttk.Button(top, text="Построить", command=self.draw).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Label(top, text="Масштаб:").pack(side=tk.LEFT)
        self.scale = tk.Scale(top, from_=10, to=48, orient=tk.HORIZONTAL, showvalue=False, length=90, command=self._on_scale)
        self.scale.set(self.cell)
        self.scale.pack(side=tk.LEFT)

        self.canvas = tk.Canvas(self, width=self.width, height=self.height, bg="white")
        self.canvas.pack(padx=8, pady=(0, 8))
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.draw()

    def _on_scale(self, val):
        self.cell = int(float(val))
        self.draw()

    def _on_wheel(self, event):
        new_val = max(10, min(48, self.cell + (2 if event.delta > 0 else -2)))
        self.scale.set(new_val)

    def draw(self):
        try:
            x1, y1, x2, y2 = int(self.x1.get()), int(self.y1.get()), int(self.x2.get()), int(self.y2.get())
            pixels = ALGORITHMS[self.alg_var.get()](x1, y1, x2, y2)
        except ValueError as err:
            messagebox.showerror("Ошибка", f"Нужны целые числа.\n{err}")
            return

        self.canvas.delete("all")
        s = self.cell
        ox = self.width / 2
        oy = self.height / 2

        min_k_x = int(-ox // s) - 1
        max_k_x = int((self.width - ox) // s) + 1
        min_k_y = int((oy - self.height) // s) - 1
        max_k_y = int(oy // s) + 1

        for gx, gy in pixels:
            x_left = ox + gx * s
            x_right = ox + (gx + 1) * s
            y_top = oy - (gy + 1) * s
            y_bottom = oy - gy * s
            self.canvas.create_rectangle(x_left, y_top, x_right, y_bottom, fill="#6BA4E7", outline="#3B6EA5")

        for kx in range(min_k_x, max_k_x + 1):
            x = ox + kx * s
            self.canvas.create_line(x, 0, x, self.height, fill="#E0E0E0")
        for ky in range(min_k_y, max_k_y + 1):
            y = oy - ky * s
            self.canvas.create_line(0, y, self.width, y, fill="#E0E0E0")

        self.canvas.create_line(0, oy, self.width, oy, fill="#222222", width=2)
        self.canvas.create_line(ox, 0, ox, self.height, fill="#222222", width=2)
        self.canvas.create_text(self.width - 10, oy - 11, text="X", font=("Arial", 9, "bold"))
        self.canvas.create_text(ox + 11, 10, text="Y", font=("Arial", 9, "bold"))

        step_lbl = 1 if s >= 26 else (2 if s >= 16 else 4)
        for kx in range(min_k_x, max_k_x + 1):
            if kx % step_lbl == 0:
                x = ox + kx * s
                lbl = "0" if kx == 0 else str(kx)
                self.canvas.create_text(x, oy + 11, text=lbl, font=("Arial", 7), fill="#555555")
        for ky in range(min_k_y, max_k_y + 1):
            if ky != 0 and ky % step_lbl == 0:
                y = oy - ky * s
                self.canvas.create_text(ox - 12, y, text=str(ky), font=("Arial", 7), fill="#555555")

        if self.alg_var.get().startswith("Брезенхем (окружность"):
            r = abs(x2 - x1)
            self.canvas.create_oval(ox + (x1 - r) * s, oy - (y1 + r) * s, ox + (x1 + r) * s, oy - (y1 - r) * s, outline="#C82333", width=2)
        else:
            self.canvas.create_line(ox + x1 * s, oy - y1 * s, ox + x2 * s, oy - y2 * s, fill="#C82333", width=2)


if __name__ == "__main__":
    App().mainloop()