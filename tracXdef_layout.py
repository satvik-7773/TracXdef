"""
AxisDef's - TracXdef Layout Module

2D Trajectory Analysis and Mapping Simulator 

Components:
1) Responsive GUI Layout with CustomTkinter
2) Seggregated Header, Input, Summary, Graph, and Footer Sections
3) Progress Bar and Status Label for Simulation Feedback
 
"""

import customtkinter as ctk


class MissileLayout(ctk.CTkFrame):
    
    
    def __init__(self, master, **kwargs):
        
        
        super().__init__(master, **kwargs)

        self.grid_rowconfigure(0, weight=1)
        
        self.grid_columnconfigure(0, weight=1)

        self.scroll_frame = ctk.CTkScrollableFrame(self,fg_color="transparent",corner_radius=0)

        self.scroll_frame.grid(row=0,column=0,sticky="nsew")

        self.scroll_frame.grid_columnconfigure(0, weight=1)

        self.header_frame = ctk.CTkFrame(self.scroll_frame,fg_color="transparent")

        self.header_frame.grid(row=0,column=0,sticky="ew",padx=20,pady=(15,5))

        self.title = ctk.CTkLabel(self.header_frame,text="TracXdef V4",font=("Segoe UI",28,"bold"))

        self.title.pack(anchor="w")

        self.subtitle = ctk.CTkLabel(self.header_frame,text="Trajectory Propagation & Flight Dynamics Simulator",font=("Segoe UI",13),text_color="gray70")

        self.subtitle.pack(anchor="w")


        self.dashboard = ctk.CTkFrame(self.scroll_frame,corner_radius=12)
    
        self.dashboard.grid(row=1,column=0,sticky="nsew",padx=20,pady=10)

        self.dashboard.grid_columnconfigure(0,weight=1)

        self.dashboard.grid_columnconfigure(1,weight=2)


        self.input_panel = ctk.CTkFrame(self.dashboard)

        self.input_panel.grid(row=0,column=0,sticky="nsw",padx=15,pady=15)
    

        self.summary_panel = ctk.CTkFrame(self.dashboard)

        self.summary_panel.grid(row=0,column=1,sticky="nsew",padx=15,pady=15)
        
        self.inputs = {}

        fields = [
            ("Launch Angle (Deg)", "angle"),
            ("Engine Thrust (N)", "thrust"),
            ("Burn Time (s)", "burn"),
            ("Payload Mass (kg)", "payload"),
            ("Fuel Mass (kg)", "fuel"),
            ("Body Mass (kg)", "body"),
            ("Drag Coefficient", "dc"),
            ("Cross Section Area (m²)", "ac")
        ]

        
        input_title = ctk.CTkLabel(self.input_panel,text="Mission Inputs",font=("Segoe UI", 18, "bold"))

        input_title.pack(pady=(10,20))
        
        
        for label_text, key in fields:
            
            row = ctk.CTkFrame(self.input_panel, fg_color="transparent")
            
            row.pack(fill="x", padx=15, pady=6)

            
            lbl = ctk.CTkLabel(row,text=label_text,width=170,anchor="w")

            lbl.pack(side="left")

            
            entry = ctk.CTkEntry(row,width=145,placeholder_text="0.0")

            entry.pack(side="right")

            self.inputs[key] = entry

        
        self.run_btn = ctk.CTkButton(self.input_panel,text="Launch Simulation",height=42,font=("Segoe UI",15,"bold"),fg_color="#0066CC",hover_color="#004C99",command=self.start_progress_animation)

        self.run_btn.pack(fill="x",padx=20,pady=20)    


        summary_title = ctk.CTkLabel(self.summary_panel,text="Mission Summary",font=("Segoe UI",18,"bold"))

        summary_title.pack(pady=(10,20))
    
        
        self.metric_cards = {}

        metrics = ["Range","Flight Time","Peak Altitude","Peak Velocity","Peak Mach","Maximum Drag"]

        cards = ctk.CTkFrame(self.summary_panel,fg_color="transparent")

        cards.grid_rowconfigure(0, weight=1)
        
        cards.grid_rowconfigure(1, weight=1)
        
        cards.grid_rowconfigure(2, weight=1)

        cards.pack(fill="both",expand=True,padx=10)

        
        for i, metric in enumerate(metrics):

            card = ctk.CTkFrame(cards,corner_radius=10,height=75)

            card.grid(row=i//2,column=i%2,padx=10,pady=10,sticky="nsew")

            
            title = ctk.CTkLabel(card,text=metric,font=("Segoe UI",13))

            title.pack(pady=(12,0))

            
            value = ctk.CTkLabel(card,text="---",font=("Segoe UI",20,"bold"))

            value.pack()

            self.metric_cards[metric] = value

        
        cards.grid_columnconfigure(0,weight=1)
        
        cards.grid_columnconfigure(1,weight=1)

        
        self.graph_panel = ctk.CTkFrame(self.scroll_frame,corner_radius=12)

        self.graph_panel.grid(row=2,column=0,sticky="nsew",padx=20,pady=(0,15), ipady=10)

        
        for row in range(3):
            
            self.graph_panel.grid_rowconfigure(row, weight=1)

        
        for column in range(2):
            
            self.graph_panel.grid_columnconfigure(column, weight=1)
        
        
        self.graph_frames = {}
        
        graph_titles = ["Altitude vs Range","Velocity vs Time","Fuel vs Range","Mach vs Altitude","Drag vs Altitude","Thrust vs Time"]

        
        for index, title in enumerate(graph_titles):

            graph = ctk.CTkFrame(self.graph_panel,corner_radius=10)

            graph.grid(row=index // 2,column=index % 2,padx=15,pady=15,sticky="nsew")

            graph.grid_rowconfigure(1, weight=1) 
            
            graph.grid_columnconfigure(0, weight=1)

            
            heading = ctk.CTkLabel(graph,text=title,font=("Segoe UI",14,"bold"))

            heading.grid(row=0,column=0,pady=(12,8))

            
            placeholder = ctk.CTkLabel(graph,text="Awaiting Simulation",text_color="gray60")

            placeholder.grid(row=1,column=0,sticky="nsew")

            self.graph_frames[title] = graph

        
        self.footer = ctk.CTkFrame(self.scroll_frame,height=60,corner_radius=12)

        self.footer.grid(row=3,column=0,sticky="ew",padx=20,pady=(0,20))
        
        self.footer.grid_columnconfigure(0, weight=1)
        
        self.footer.grid_columnconfigure(1, weight=0)
        
        self.footer.grid_columnconfigure(2, weight=0)
        
        self.footer.grid_columnconfigure(3, weight=0)

        
        self.status_label = ctk.CTkLabel(self.footer,text="Simulation Ready",font=("Segoe UI",13))

        self.status_label.grid(row=0,column=0,padx=15,pady=12,sticky="w")

        
        self.progressbar = ctk.CTkProgressBar(self.footer,width=180)

        self.progressbar.grid(row=0,column=1,padx=10)

        self.progressbar.set(0)

        
    def start_progress_animation(self):
        
        self.progressbar.set(0) 
        
        self.update_bar(0)

    def update_bar(self, current_val):
        
        if current_val<=1:
            
            self.progressbar.set(current_val)
            
            self.after(25, lambda: self.update_bar(current_val + 0.04))

#end of the file - designed and written by - @satvik-7773 (GitHub) - 2026