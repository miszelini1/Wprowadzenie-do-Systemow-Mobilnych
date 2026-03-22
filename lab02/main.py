import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv


class CleanBaseStationSim:
    def __init__(self, root):
        self.root = root
        self.root.title("Symulator Stacji Bazowej")
        self.root.geometry("1100x820")
        self.root.configure(bg="#f0f0f0")

        self.is_running = False
        self.current_time = 0
        self.channels = []
        self.queue = []

        self.history_rho, self.history_q, self.history_w = [], [], []
        self.served_count = 0
        self.rejected_count = 0

        self.setup_ui()

    def setup_ui(self):
        p_frame = ttk.LabelFrame(self.root, text=" Parametry ")
        p_frame.place(x=20, y=20, width=260, height=320)

        self.vars = {
            "channels": tk.IntVar(value=10),
            "queue_max": tk.IntVar(value=10),
            "lambda": tk.DoubleVar(value=1.5),
            "mean": tk.DoubleVar(value=15.0),
            "std": tk.DoubleVar(value=5.0),
            "min": tk.DoubleVar(value=5.0),
            "max": tk.DoubleVar(value=40.0),
            "sim_time": tk.IntVar(value=60)
        }

        labels = ["Liczba kanałów:", "Długość kolejki:", "Lambda (λ):", "Śr. czas (N):", "Odchylenie (σ):", "Min czas:",
                  "Max czas:", "Czas symulacji:"]
        for i, (key, var) in enumerate(self.vars.items()):
            ttk.Label(p_frame, text=labels[i]).grid(row=i, column=0, sticky="w", padx=10, pady=4)
            ttk.Entry(p_frame, textvariable=var, width=12).grid(row=i, column=1, padx=10)

        ttk.Label(self.root, text="STAN KANAŁÓW", font=("Arial", 10, "bold")).place(x=20, y=360)
        self.canvas_ch = tk.Canvas(self.root, width=260, height=360, bg="white", relief="sunken", border=2)
        self.canvas_ch.place(x=20, y=385)
        self.rects = []

        self.lbl_info = tk.Label(self.root, text="Kolejka: 0\nObsłużone: 0\nOdrzucone: 0", font=("Arial", 11),
                                 justify="left", bg="#f0f0f0")
        self.lbl_info.place(x=20, y=755)

        self.fig = plt.Figure(figsize=(6, 8), dpi=100)
        self.fig.patch.set_facecolor('#f0f0f0')
        self.ax_ro = self.fig.add_subplot(311)
        self.ax_q = self.fig.add_subplot(312)
        self.ax_w = self.fig.add_subplot(313)
        self.fig.subplots_adjust(left=0.15, right=0.95, hspace=0.7, top=0.95, bottom=0.1)

        self.canvas_plt = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas_plt.get_tk_widget().place(x=310, y=20, width=760, height=720)

        bottom_frame = tk.Frame(self.root, bg="#f0f0f0")
        bottom_frame.place(x=310, y=755, width=760, height=50)

        self.btn_start = tk.Button(bottom_frame, text="START SYMULACJI", bg="#4CAF50", fg="white",
                                   font=("Arial", 12, "bold"), command=self.start_sim, width=20)
        self.btn_start.pack(side="left", padx=10)

        self.lbl_timer = tk.Label(bottom_frame, text="Czas symulacji: 0 / 0", font=("Arial", 14, "bold"),
                                  bg="#f0f0f0", fg="black")
        self.lbl_timer.pack(side="right", padx=20)

    def start_sim(self):
        if self.is_running: return
        try:
            num_ch = self.vars["channels"].get()
            if num_ch <= 0: raise ValueError
        except:
            messagebox.showerror("Błąd", "Wprowadź poprawną liczbę kanałów.")
            return

        self.channels = [0.0] * num_ch
        self.queue = []
        self.history_rho, self.history_q, self.history_w = [], [], []
        self.served_count, self.rejected_count, self.current_time = 0, 0, 0
        self.is_running = True

        self.canvas_ch.delete("all")
        self.rects = []

        max_rows = 12
        for i in range(num_ch):
            col, row = i // max_rows, i % max_rows
            x, y = 10 + (col * 80), 10 + (row * 28)
            r = self.canvas_ch.create_rectangle(x, y, x + 70, y + 22, fill="#2ecc71", outline="black")
            self.canvas_ch.create_text(x + 35, y + 11, text=f"CH {i + 1}", font=("Arial", 7))
            self.rects.append(r)

        self.tick()

    def tick(self):
        if not self.is_running: return
        max_t = self.vars["sim_time"].get()
        if self.current_time >= max_t:
            self.finish_sim()
            return

        self.current_time += 1

        for i in range(len(self.channels)):
            if self.channels[i] > 0:
                self.channels[i] -= 1

            if self.channels[i] <= 0:
                if len(self.queue) > 0:
                    self.channels[i] = self.queue.pop(0)
                    self.served_count += 1
                    self.canvas_ch.itemconfig(self.rects[i], fill="#e74c3c")
                else:
                    self.channels[i] = 0
                    self.canvas_ch.itemconfig(self.rects[i], fill="#2ecc71")
            else:
                self.canvas_ch.itemconfig(self.rects[i], fill="#e74c3c")

        incoming = np.random.poisson(self.vars["lambda"].get())
        for _ in range(incoming):
            dur = max(self.vars["min"].get(), min(self.vars["max"].get(),
                                                  np.random.normal(self.vars["mean"].get(), self.vars["std"].get())))

            placed = False
            for i in range(len(self.channels)):
                if self.channels[i] <= 0:
                    self.channels[i] = dur
                    self.served_count += 1
                    self.canvas_ch.itemconfig(self.rects[i], fill="#e74c3c")
                    placed = True
                    break
            if not placed:
                if len(self.queue) < self.vars["queue_max"].get():
                    self.queue.append(dur)
                else:
                    self.rejected_count += 1

        rho = sum(1 for c in self.channels if c > 0) / len(self.channels)
        self.history_rho.append(rho)
        self.history_q.append(len(self.queue))
        self.history_w.append(np.mean(self.history_q) if self.history_q else 0)

        self.lbl_timer.config(text=f"Czas symulacji: {self.current_time} / {max_t}")
        self.lbl_info.config(
            text=f"Kolejka: {len(self.queue)} / {self.vars['queue_max'].get()}\nObsłużone: {self.served_count}\nOdrzucone: {self.rejected_count}")
        self.update_plots()
        self.root.after(1000, self.tick)

    def update_plots(self):
        t = range(len(self.history_rho))
        for ax, data, title, color in zip([self.ax_ro, self.ax_q, self.ax_w],
                                          [self.history_rho, self.history_q, self.history_w],
                                          ["Roi (Obciążenie)", "Q (Długość kolejki)", "W (Śr. czas oczekiwania)"],
                                          ['g', 'r', 'b']):
            ax.clear()
            ax.plot(t, data, color)
            ax.set_title(title, fontsize=10)
            ax.grid(True, alpha=0.3)
        self.canvas_plt.draw()

    def finish_sim(self):
        self.is_running = False
        with open("wyniki_symulacji.csv", mode="w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Sekunda", "Rho", "Q", "W"])
            for i in range(len(self.history_rho)):
                writer.writerow([i + 1, self.history_rho[i], self.history_q[i], self.history_w[i]])
        messagebox.showinfo("Koniec", "Symulacja ukończona.\nWyniki zapisano do pliku CSV.")


if __name__ == "__main__":
    root = tk.Tk()
    app = CleanBaseStationSim(root)
    root.mainloop()
