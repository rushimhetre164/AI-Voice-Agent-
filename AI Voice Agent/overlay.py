import tkinter as tk

class AlexaIndicator:
    def __init__(self):
        self.root = tk.Tk()
        # Larger window to accommodate the glow effect
        self.root.geometry("60x60+50+50") 
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        
        # Transparency settings
        self.root.config(bg='black')
        self.root.attributes("-transparentcolor", "black") 
        
        # Animation Variables
        self.pulse_size = 0
        self.growing = True
        self.current_state = "idle"

        # Canvas for drawing the dot and glow
        self.canvas = tk.Canvas(self.root, width=60, height=60, bg='black', highlightthickness=0)
        self.canvas.pack()
        
        # Draw the Glow Ring (starts hidden)
        self.glow = self.canvas.create_oval(5, 5, 55, 55, outline="", width=2)
        # Draw the main Center Dot
        self.dot = self.canvas.create_oval(15, 15, 45, 45, fill="#34A853", outline="")

        # Interaction bindings
        self.root.bind("<ButtonPress-1>", self.start_move)
        self.root.bind("<B1-Motion>", self.on_motion)
        
        # Start the animation loop
        self.animate()

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def on_motion(self, event):
        new_x = self.root.winfo_x() + (event.x - self.x)
        new_y = self.root.winfo_y() + (event.y - self.y)
        self.root.geometry(f"+{new_x}+{new_y}")

    def update_status(self, state):
        self.current_state = state
        colors = {
            "idle": "#34A853",      # Green
            "listening": "#EA4335", # Red
            "speaking": "#4285F4",  # Blue
            "offline": "#70757a"    # Gray
        }
        color = colors.get(state, "#70757a")
        self.canvas.itemconfig(self.dot, fill=color)
        
        # Update glow color to match a lighter version of the state
        if state != "idle":
            self.canvas.itemconfig(self.glow, outline=color)
        else:
            self.canvas.itemconfig(self.glow, outline="")

    def animate(self):
        """The Pulse Effect Logic"""
        if self.current_state in ["listening", "speaking"]:
            # Pulse the glow ring size
            if self.growing:
                self.pulse_size += 1
                if self.pulse_size >= 8: self.growing = False
            else:
                self.pulse_size -= 1
                if self.pulse_size <= 0: self.growing = True
            
            # Resize the glow ring based on pulse_size
            padding = 10 - self.pulse_size
            self.canvas.coords(self.glow, padding, padding, 60-padding, 60-padding)
        else:
            # Hide glow when idle
            self.canvas.coords(self.glow, 0, 0, 0, 0)

        # Run this function again in 50 milliseconds
        self.root.after(50, self.animate)

if __name__ == "__main__":
    app = AlexaIndicator()
    app.update_status("listening") # Test with listening state
    app.root.mainloop()