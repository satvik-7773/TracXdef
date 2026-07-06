import threading

import customtkinter as ctk

import numpy as np

from matplotlib.figure import Figure

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


from tracXdef_main import MissileApp

import tracXdef_logic as logic


class MonteCarloApp(MissileApp):
    
    
    def __init__(self):
        
        super().__init__()
        
        self.title("TracXdef V4 - Monte Carlo Sim")
        
        
        self.iterations = 1000 
        
        self.all_telemetry = []
        
        self.variances = {"thrust": 0.01,"dc": 0.02,"mass": 0.01}
        
        self.settings_btn = ctk.CTkButton(self.ui.input_panel, text="⚙️ Variance Settings", fg_color="#444444", hover_color="#555555",command=self.open_settings)
        
        self.settings_btn.pack(fill="x", padx=20, pady=(0, 20))

    
    def open_settings(self):
        
        settings_win = ctk.CTkToplevel(self)
        
        settings_win.title("Variance Settings (%)")
        
        settings_win.geometry("300x250")
        
        settings_win.attributes("-topmost", True)
        
        
        ctk.CTkLabel(settings_win, text="Thrust Variance (%)").pack(pady=(10,0))
        
        thrust_entry = ctk.CTkEntry(settings_win)
        
        thrust_entry.insert(0, str(self.variances["thrust"] * 100))
        
        thrust_entry.pack()

        
        ctk.CTkLabel(settings_win, text="Drag Coefficient Variance (%)").pack(pady=(10,0))
        
        dc_entry = ctk.CTkEntry(settings_win)
        
        dc_entry.insert(0, str(self.variances["dc"] * 100))
        
        dc_entry.pack()

        
        
        def save_settings():
            
            self.variances["thrust"] = float(thrust_entry.get()) / 100
            
            self.variances["dc"] = float(dc_entry.get()) / 100
            
            settings_win.destroy()
            
            self.ui.status_label.configure(text="STATUS: Variances Updated")

        ctk.CTkButton(settings_win, text="Save Parameters", command=save_settings).pack(pady=20)

    
    
    def run_simulation(self):
        
        self.ui.run_btn.configure(state="disabled")
        
        self.ui.progressbar.set(0)
        
        self.ui.status_label.configure(text=f"STATUS: Initializing {self.iterations} Iterations...")
        
        
        try:
            
            v = {k: float(val.get()) for k, val in self.ui.inputs.items()}
        
        except ValueError:
            
            self.ui.status_label.configure(text="Error: Invalid Input")
            
            self.ui.run_btn.configure(state="normal")
            
            return
            
        
        sim_thread = threading.Thread(target=self.simulation_worker, args=(v,), daemon=True)
        
        sim_thread.start()

    
    
    def simulation_worker(self, v):
        
        metrics = {"ranges": [], "times": [], "altitudes": [], "velocities": [], "machs": [], "drags": []}
        
        self.all_telemetry = []
        
        
        best_score = -float('inf')
        
        optimal_inputs = {}
        
        
        for i in range(self.iterations):
            
            random_dc = np.random.normal(v['dc'], v['dc'] * self.variances["dc"])
            
            random_thrust = np.random.normal(v['thrust'], v['thrust'] * self.variances["thrust"])
            
            
            rng, flt_time, telemetry = logic.calculate_mission(v['angle'], random_thrust, v['burn'], v['payload'], v['fuel'], v['body'],random_dc, self.dt, v['ac'], self.Ae )
            
            metrics["ranges"].append(rng)
            
            metrics["times"].append(flt_time)
            
            metrics["altitudes"].append(max(telemetry["altitude"]))
            
            metrics["velocities"].append(max(telemetry["velocity"]))
            
            metrics["machs"].append(max(telemetry["mach"]))
            
            metrics["drags"].append(max(telemetry["drag"]))
            
            self.all_telemetry.append(telemetry)
            
            score = (rng * 0.8) - (flt_time * 100) 
            
            
            if score > best_score:
                
                best_score = score
                
                optimal_inputs = {"range": rng,"time": flt_time,"thrust_used": random_thrust,"dc_encountered": random_dc}
                
            
            if i % 25 == 0 or i == self.iterations - 1:
                
                progress_fraction = (i + 1) / self.iterations
                
                self.after(0, self.update_progress_ui, progress_fraction, i + 1)
        
        
        self.after(0, self.finalize_simulation, metrics, optimal_inputs)

    
    
    def update_progress_ui(self, fraction, current_iter):
        
        self.ui.progressbar.set(fraction)
        
        self.ui.status_label.configure(text=f"STATUS: Running {current_iter}/{self.iterations}...")

    
    
    def finalize_simulation(self, metrics, optimal_inputs):
        
        self.ui.metric_cards["Range"].configure(text=f"{np.mean(metrics['ranges'])/1000:.2f} km")
        
        self.ui.metric_cards["Flight Time"].configure(text=f"{np.mean(metrics['times']):.2f} s")
        
        self.ui.metric_cards["Peak Altitude"].configure(text=f"{np.mean(metrics['altitudes']):.0f} m")
        
        self.ui.metric_cards["Peak Velocity"].configure(text=f"{np.mean(metrics['velocities']):.0f} m/s")
        
        self.ui.metric_cards["Peak Mach"].configure(text=f"{np.mean(metrics['machs']):.2f}")
        
        self.ui.metric_cards["Maximum Drag"].configure(text=f"{np.mean(metrics['drags']):.0f} N")
        
        
        optimal_msg = (f"Optimal Flight Found! Range: {optimal_inputs['range']/1000:.2f}km | "f"Time: {optimal_inputs['time']:.1f}s")
        
        self.ui.status_label.configure(text=optimal_msg)
        
        self.prepare_mc_graphs()
        
        
        self.ui.run_btn.configure(state="normal")

    
    
    def plot_mc_graph(self, frame, x_key, y_key, title, x_label, y_label):
        
        for widget in frame.winfo_children():
            
            widget.destroy()

        
        figure = Figure(figsize=(6, 4), dpi=100)
        
        figure.patch.set_facecolor("#2B2B2B")
        
        axis = figure.add_subplot(111)

        
        for telemetry in self.all_telemetry:
            
            axis.plot(telemetry[x_key], telemetry[y_key], linewidth=0.8, color="#1f77b4", alpha=0.03) 

        
        min_length = min(len(t[x_key]) for t in self.all_telemetry)
        
        x_matrix = np.array([t[x_key][:min_length] for t in self.all_telemetry])
        
        y_matrix = np.array([t[y_key][:min_length] for t in self.all_telemetry])
        
        
        mean_x = np.mean(x_matrix, axis=0)
        
        mean_y = np.mean(y_matrix, axis=0)
        
        std_y = np.std(y_matrix, axis=0)
        
        
        upper_bound = mean_y + (3 * std_y)
        
        lower_bound = mean_y - (3 * std_y)
        
        
        axis.plot(mean_x, mean_y, linewidth=2, color="#FFD700", label="Mean")
        
        axis.plot(mean_x, upper_bound, linewidth=1.5, linestyle="--", color="#FF4500", alpha=0.9)
        
        axis.plot(mean_x, lower_bound, linewidth=1.5, linestyle="--", color="#FF4500", alpha=0.9)

        
        axis.set_title(title, fontsize=10, fontweight="bold", color="white")
        
        axis.set_xlabel(x_label, fontsize=9, color="white")
        
        axis.set_ylabel(y_label, fontsize=9, color="white")
        
        axis.set_facecolor("#2B2B2B")
        
        axis.tick_params(axis='x', colors='white')
        
        axis.tick_params(axis='y', colors='white')
        
        axis.grid(True, linestyle="--", linewidth=0.5, alpha=0.25)
        
        axis.spines["top"].set_visible(False)
        
        axis.spines["right"].set_visible(False)
        
        figure.tight_layout()

        
        canvas = FigureCanvasTkAgg(figure, master=frame)
        
        canvas.draw()
        
        canvas.get_tk_widget().pack(fill="both", expand=True)


    
    def prepare_mc_graphs(self):
        
        self.plot_mc_graph(self.ui.graph_frames["Altitude vs Range"], "downrange", "altitude", "Altitude vs Range", "Range (m)", "Altitude (m)")
        
        self.plot_mc_graph(self.ui.graph_frames["Velocity vs Time"], "time", "velocity", "Velocity vs Time", "Time (s)", "Velocity (m/s)")
        
        self.plot_mc_graph(self.ui.graph_frames["Fuel vs Range"], "downrange", "fuel_mass", "Fuel vs Range", "Range (m)", "Fuel Mass (kg)")
        
        self.plot_mc_graph(self.ui.graph_frames["Mach vs Altitude"], "altitude", "mach", "Mach vs Altitude", "Altitude (m)", "Mach Number")
        
        self.plot_mc_graph(self.ui.graph_frames["Drag vs Altitude"], "altitude", "drag", "Drag vs Altitude", "Altitude (m)", "Drag Force (N)")
        
        self.plot_mc_graph(self.ui.graph_frames["Thrust vs Time"], "time", "thrust", "Thrust vs Time", "Time (s)", "Thrust Force (N)")



if __name__ == "__main__":
    
    app = MonteCarloApp()
    
    app.mainloop()

#end of the file - designed and written by - @satvik-7773 (GitHub) - 2026    