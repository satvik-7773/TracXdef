"""
AxisDef's - TracXdef Main Module

2D Trajectory Analysis and Mapping Simulator 

Components:
1) Main window and GUI layout
2) Metric cards and graph plotting


"""
import customtkinter as ctk

from tracXdef_layout import MissileLayout

import tracXdef_logic as logic

from matplotlib.figure import Figure

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class MissileApp(ctk.CTk):
    
    
    def __init__(self):
        

        super().__init__()
        
        self.title("AXISDEF Dynamics")
        
        self.geometry("1650x980")
        
        
        self.dt = 0.05 
        
        self.Ae = 0.85 

        
        self.ui = MissileLayout(self)
        
        self.ui.pack(fill="both", expand=True)
        
        self.ui.run_btn.configure(command=self.run_simulation)

        self.graph_data = { "trajectory": None,
                            "velocity": None,
                            "fuel": None,
                            "mach": None,
                            "drag": None,
                            "thrust": None}

        self.telemetry = {}

        
        self.range = 0.0
        
        self.flight_time = 0.0

        self.peak_altitude = 0.0
        
        self.peak_velocity = 0.0
        
        self.peak_mach = 0.0
        
        self.max_drag = 0.0
        
        self.burn_time = 0.0


    def run_simulation(self):
        
        try:
            
            self.ui.status_label.configure(text="STATUS: Running Simulation...")
            self.update()

            
            v = {k: float(v.get()) for k, v in self.ui.inputs.items()}

            
            rng, flt_time, telemetry = logic.calculate_mission(
                
                v['angle'], v['thrust'], v['burn'], 
                
                v['payload'], v['fuel'], v['body'],
                
                v['dc'],     
                
                self.dt,     
                
                v['ac'],      
                
                self.Ae       
            )

            self.ui.status_label.configure(text="Simulation Complete")
            
            
            self.telemetry = telemetry
            
            self.range = rng
            
            self.flight_time = flt_time

            self.update_summary_cards()
            
            self.prepare_graph_data()
        
            
            
            self.ui.metric_cards["Range"].configure(text=f"{rng/1000:.2f} km")

            self.ui.metric_cards["Flight Time"].configure(text=f"{flt_time:.2f} s")

            self.ui.metric_cards["Peak Altitude"].configure(text=f"{self.peak_altitude:.0f} m")

            self.ui.metric_cards["Peak Velocity"].configure(text=f"{self.peak_velocity:.0f} m/s")

            self.ui.metric_cards["Peak Mach"].configure(text=f"{self.peak_mach:.2f}")

            self.ui.metric_cards["Maximum Drag"].configure(text=f"{self.max_drag:.0f} N")
            
        
        except ValueError:
            
            self.ui.status_label.configure(text="Error: Invalid Input")


    def update_summary_cards(self):
            
            self.peak_altitude = max(self.telemetry["altitude"])

            self.peak_velocity = max(self.telemetry["velocity"])

            self.peak_mach = max(self.telemetry["mach"])

            self.max_drag = max(self.telemetry["drag"])

            self.burn_time = max(self.telemetry["time"])
    
    
    def plot_graph(self,frame,x_data,y_data,title,x_label,y_label):
         
         
         for widget in frame.winfo_children():
            
             widget.destroy()

         
         figure = Figure(figsize=(6, 4), dpi=100)
         
         figure.patch.set_facecolor("#2B2B2B")
         
         
         axis = figure.add_subplot(111)

         axis.plot(x_data,y_data,linewidth=2.8,color="#1f77b4")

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
    
    
    def prepare_graph_data(self):
        
        self.graph_data = {

    "trajectory": (
        self.telemetry["downrange"],
        self.telemetry["altitude"]
    ),

    "velocity": (
        self.telemetry["time"],
        self.telemetry["velocity"]
    ),

    "fuel": (
        self.telemetry["downrange"],
        self.telemetry["fuel_mass"]
    ),

    "mach": (
        self.telemetry["altitude"],
        self.telemetry["mach"]
    ),

    "drag": (
        self.telemetry["altitude"],
        self.telemetry["drag"]
    ),

    "thrust": (
        self.telemetry["time"],
        self.telemetry["thrust"]
    )
        }
        
        self.plot_graph(self.ui.graph_frames["Altitude vs Range"],*self.graph_data["trajectory"],"Altitude vs Range","Range (m)","Altitude(m)")
        
        self.plot_graph(self.ui.graph_frames["Velocity vs Time"],*self.graph_data["velocity"],"Velocity vs Time","Time (s)","Velocity (m/s)")
        
        self.plot_graph(self.ui.graph_frames["Fuel vs Range"],*self.graph_data["fuel"],"Fuel vs Range","Range (m)","Fuel Mass (kg)")
        
        self.plot_graph(self.ui.graph_frames["Mach vs Altitude"],*self.graph_data["mach"],"Mach vs Altitude","Altitude (m)","Mach Number")
        
        self.plot_graph(self.ui.graph_frames["Drag vs Altitude"],*self.graph_data["drag"],"Drag vs Altitude","Altitude (m)","Drag Force (N)")
        
        self.plot_graph(self.ui.graph_frames["Thrust vs Time"],*self.graph_data["thrust"],"Thrust vs Time","Time (s)","Thrust Force (N)")


if __name__ == "__main__":
    app = MissileApp()
    app.mainloop() 

#end of the file - designed and written by - @satvik-7773 (GitHub) - 2026