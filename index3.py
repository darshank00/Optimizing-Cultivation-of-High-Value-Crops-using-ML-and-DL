import tkinter as tk
from tkinter import filedialog, Label, Button, Canvas, Text, messagebox
# --- Import Pillow/ImageTk for background image handling ---
from PIL import Image, ImageTk
import numpy as np
import tensorflow as tf
import os
import pyttsx3
import subprocess
from PIL import Image, ImageTk
# --- Global Configurations ---
# --- Image Path (CHANGE THIS TO YOUR IMAGE FILE NAME) ---
GLOBAL_BG_IMAGE_PATH = 'background.jpg'  # Ensure this file exists!
# --- Sidebar and Styling ---
SIDEBAR_WIDTH = 250
SIDEBAR_BG = "#2C3E50"  # Dark Blue-Gray
BUTTON_BG = "#34495E"  # Slightly Lighter Dark Gray
BUTTON_HOVER = "#4A627A"  # For a nice hover effect
BUTTON_FG = "white"
ACTIVE_BUTTON_BG = "#3498DB"  # Bright Blue for the active tab
CONTENT_BG = "white"  # Used as a fall back/label background color

# Load the trained model and labels (keeping the same error handling)
try:
    model = tf.keras.models.load_model('keras_Model.h5')
    with open('labels.txt', 'r') as f:
        label_names = [line.strip() for line in f]
except Exception as e:
    # Using dummy data for development if files are missing
    print(f"Error loading model or labels: {e}")


    class DummyModel:
        def predict(self, processed_image):
            return np.array([[0.1, 0.7, 0.2]])


    model = DummyModel()
    label_names = ["Arecanut Healthy", "Pomegranate Blight", "Arecanut Yellow Leaf"]


# ----------------------------------------------------------------------
# --- Helper Class for Background Image ---
# ----------------------------------------------------------------------

class BackgroundFrame(tk.Frame):
    """A Frame that draws a background image using a Canvas."""

    def __init__(self, master, app_instance, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.app = app_instance

        # 1. Canvas to hold the background image
        self.canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # 2. Frame container for all actual widgets, placed on the canvas
        self.content_container = tk.Frame(self.canvas, bg=CONTENT_BG)
        # Using .pack() here works because it's inside the Canvas widget
        self.content_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Create a window on the canvas to hold the content_container
        self.canvas_window = self.canvas.create_window(0, 0, window=self.content_container,
                                                       anchor="nw", tags="content_window")

        # Bind resize event
        self.bind('<Configure>', self._resize_bg)
        self.current_img = None
        self.photo = None

        try:
            self.image = Image.open(GLOBAL_BG_IMAGE_PATH)
        except FileNotFoundError:
            print(f"Warning: Background image not found at '{GLOBAL_BG_IMAGE_PATH}'. Using solid color.")
            self.image = None
            self.canvas.config(bg=CONTENT_BG)

    def _resize_bg(self, event):
        """Resize the background image to fit the canvas dimensions."""
        w, h = event.width, event.height

        # 1. Resize and display background image
        if self.image:
            if w < 1 or h < 1: return
            original_width, original_height = self.image.size
            ratio = max(w / original_width, h / original_height)
            new_size = (int(original_width * ratio), int(original_height * ratio))

            self.current_img = self.image.resize(new_size, Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(self.current_img)

            self.canvas.delete("bg_img")
            self.canvas.create_image(w // 2, h // 2, image=self.photo, anchor="center", tags="bg_img")

        # 2. Ensure content container always fills the canvas area
        # Need to update the size of the window created on the canvas
        self.canvas.coords(self.canvas_window, 0, 0)
        self.canvas.itemconfig(self.canvas_window, width=w, height=h)


# ----------------------------------------------------------------------
# --- Page Classes Inheriting from BackgroundFrame ---
# ----------------------------------------------------------------------

class HomePage(BackgroundFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, app_instance)

        Label(self.content_container, text="Welcome to the Disease Predictor App",
              font=("Arial", 28, "bold"), bg=CONTENT_BG, fg="#1E88E5").pack(pady=40, padx=20)

        intro_text = "This application uses a deep learning model to predict diseases in Arecanut and Pomegranate crops. Navigate through the vertical menu to upload an image for prediction, get fertilizer recommendations, or find contact information. Our goal is to assist farmers in early disease detection and management for better crop yield and health."

        text_widget = Text(self.content_container, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=15, padx=15,
                           pady=15, bd=1, relief=tk.FLAT)
        text_widget.insert(tk.END, intro_text)
        text_widget.config(state=tk.DISABLED)
        text_widget.pack(pady=20, padx=50, fill="both", expand=False)

        Label(self.content_container, text="AI-Powered Crop Health Analysis", font=("Arial", 12, "italic"),
              bg=CONTENT_BG,
              fg="#888888").pack(pady=20)


class FertilizerPage(BackgroundFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, app_instance)
        self.app = app_instance

        Label(self.content_container, text="Fertilizer and Treatment Recommendations",
              font=("Arial", 28, "bold"), bg=CONTENT_BG, fg="#4CAF50").pack(pady=40, padx=20)

        info_text = (
            "This section allows you to launch external applications for detailed fertilizer "
            "and treatment recommendations based on the predicted disease or general crop health needs.\n\n"
            "**Note:** Ensure 'fertilizerRecommadation.py' and 'yield_predictor.py' are available in the same directory."
        )

        Text_widget = Text(self.content_container, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=8, padx=15, pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, info_text)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=50, fill="x", expand=False)

        button_frame = tk.Frame(self.content_container, bg=CONTENT_BG)
        button_frame.pack(pady=30)

        common_btn_style = {"font": ("Arial", 14, "bold"), "bg": "#FFA000", "fg": "black",
                            "activebackground": "#FF8F00", "relief": "raised", "bd": 3,
                            "padx": 10, "pady": 10, "width": 30}

        Button(button_frame, text="Fertilizer Recommendation 🚀",
               command=self.launch_fertilizer_tool, **common_btn_style).grid(row=0, column=0, padx=20, pady=10)

        Button(button_frame, text="Yield Prediction 🚀",
               command=self.yield_prediction, **common_btn_style).grid(row=0, column=1, padx=20, pady=10)

        Button(button_frame, text="Crop Recommendation 🚀",
               command=self.crop_recommandation, **common_btn_style).grid(row=1, column=0, columnspan=2, pady=10)

    def yield_prediction(self):
        self.app.speak_text("Launching yield prediction tool.")
        #os.system("python yield_predictor.py")
        import sys, subprocess
        subprocess.Popen([sys.executable, "yield_predictor.py"])

        self.app.speak_text("Yield prediction tool launched.")

    def launch_fertilizer_tool(self):
        self.app.speak_text("Launching fertilizer recommendation tool.")
        #os.system("python fertilizerRecommadation.py")
        import sys, subprocess
        subprocess.Popen([sys.executable, "fertilizerRecommadation.py"])
        self.app.speak_text("Fertilizer recommendation tool launched.")

    def crop_recommandation(self):
        self.app.speak_text("Launching crop_recommandation tool.")
        #os.system(["python testingCropData.py"])
        import sys, subprocess
        subprocess.Popen([sys.executable, "testingCropData.py"])


class ContactPage(BackgroundFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, app_instance)

        Label(self.content_container, text="Contact and Support",
              font=("Arial", 28, "bold"), bg=CONTENT_BG, fg="#4CAF50").pack(pady=40, padx=20)

        contact_info = "For technical support, feedback, or collaboration inquiries, please contact the development team at support@cropai.com. You can also visit our website at www.cropai.com for FAQs and more resources. We are dedicated to improving crop health and ensuring agricultural prosperity through innovative AI solutions. Your feedback is invaluable in our continuous development process."
        Text_widget = Text(self.content_container, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=10, padx=15,
                           pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, contact_info)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=50, fill="x", expand=False)


class PredictionPage(BackgroundFrame):
    def __init__(self, master, app_instance, engine):
        super().__init__(master, app_instance)
        self.engine = engine

        Label(self.content_container, text="Detection disease using CNN and YOLO",
              font=("Arial", 28, "bold"), bg=CONTENT_BG, fg="#4CAF50").pack(pady=40, padx=20)

        info_text = (
            "YOLO (You Only Look Once) and CNNs (Convolutional Neural Networks) are used for disease detection "
            "by combining CNNs' ability to extract visual features with YOLO's real-time object detection capabilities. "
            "CNNs identify and classify diseases from images, while YOLO draws bounding boxes around the detected diseased areas for localization .\n\n"
            "**Note:** click your option to detect image based on CNN and Yolo."
        )

        Text_widget = Text(self.content_container, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=8, padx=15, pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, info_text)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=50, fill="x", expand=False)

        btn_container = tk.Frame(self.content_container, bg=CONTENT_BG)
        btn_container.pack(pady=20)

        self.predictcnn_button = Button(btn_container, text="Predict with CNN", command=self.Predict_with_CNN,
                                        font=("Arial", 14, "bold"), bg="#2196F3", fg="white", width=30,
                                        activebackground="#1976D2", relief="raised", bd=3)
        self.predictcnn_button.pack(pady=10)

        self.predictyolo_button = Button(btn_container, text="Predict with Yolo", command=self.Predict_with_Yolo,
                                         font=("Arial", 14, "bold"), bg="#FFC107", fg="black", width=30,
                                         activebackground="#FFA000", relief="raised", bd=3)
        self.predictyolo_button.pack(pady=10)

    def Predict_with_Yolo(self):
        import sys, subprocess
        subprocess.Popen([sys.executable, "yologui2.py"])

    def Predict_with_CNN(self):
        import sys, subprocess
        subprocess.Popen([sys.executable, "gui.py"])


# ----------------------------------------------------------------------
# --- Main Application Class (Fixed Overlap using grid) ---
# ----------------------------------------------------------------------
class ImagePredictorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Arecanut/Pomegranate Disease Predictor")
        self.root.geometry("1500x800")
        self.root.config(bg="#f0f0f0")

        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 0.9)

        self.pages = {}

        # 1. Header Frame (Title across the top)
        self.header_frame = tk.Frame(root, bg="navy blue", height=60)
        self.header_frame.pack(fill="x")
        Label(self.header_frame, text="Arecanut and Pomegranate Disease Predictor",
              font=("Arial", 24, "bold"), bg="navy blue", fg="white").pack(pady=10)

        # 2. Main Content Container (Sidebar + Page Content)
        self.main_container = tk.Frame(root)
        self.main_container.pack(fill="both", expand=True)

        # 3. Vertical Navigation Sidebar
        self.sidebar_frame = tk.Frame(self.main_container, bg=SIDEBAR_BG, width=SIDEBAR_WIDTH)
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        # Sidebar Title/Logo
        Label(self.sidebar_frame, text="Menu", font=("Arial", 16, "bold"),
              bg=SIDEBAR_BG, fg="white").pack(pady=(20, 10))

        self.create_nav_button("Home", "Home")
        self.create_nav_button("Prediction", "Prediction")
        self.create_nav_button("Fertilizer", "Fertilizer")
        self.create_nav_button("Contact", "Contact")

        # 4. Content Area (where pages are shown)
        self.content_frame = tk.Frame(self.main_container, bg="white")
        self.content_frame.pack(side="right", fill="both", expand=True, padx=0, pady=0)

        # --- FIX: Initialize Pages using grid (0, 0) to ensure no overlap ---
        page_list = [("Home", HomePage), ("Prediction", PredictionPage),
                     ("Fertilizer", FertilizerPage), ("Contact", ContactPage)]

        for name, PageClass in page_list:
            if name == "Prediction":
                page = PageClass(self.content_frame, self, self.engine)
            else:
                page = PageClass(self.content_frame, self)

            self.pages[name] = page
            # All pages are placed at row 0, column 0, stacked on top of each other.
            page.grid(row=0, column=0, sticky="nsew")

        # Configure content_frame's grid to allow expansion
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.show_page("Home")

    def create_nav_button(self, text, page_name):
        def on_enter(event):
            if button.cget('bg') != ACTIVE_BUTTON_BG:
                button.config(bg=BUTTON_HOVER)

        def on_leave(event):
            if button.cget('bg') != ACTIVE_BUTTON_BG:
                button.config(bg=BUTTON_BG)

        button = Button(self.sidebar_frame, text=text,
                        command=lambda: self.show_page(page_name),
                        font=("Arial", 14), fg=BUTTON_FG, bg=BUTTON_BG,
                        activebackground=ACTIVE_BUTTON_BG, relief=tk.FLAT,
                        padx=10, pady=10)
        button.pack(side="top", fill="x", padx=10, pady=5)

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

        self.pages[f"button_{page_name}"] = button

    def show_page(self, page_name):
        frame = self.pages[page_name]

        # 1. Update button colors
        for name, button in self.pages.items():
            if name.startswith("button_"):
                if name == f"button_{page_name}":
                    button.config(bg=ACTIVE_BUTTON_BG)
                else:
                    button.config(bg=BUTTON_BG)

        # 2. Use tkraise() to bring the correct page to the top of the stack
        frame.tkraise()

        self.speak_text(f"Showing {page_name} page.")

    def speak_text(self, text):
        self.engine.say(text)
        self.root.after(100, self.engine.runAndWait)


if __name__ == "__main__":
    root = tk.Tk()

    # Check for Pillow and image
    try:
        Image.open(GLOBAL_BG_IMAGE_PATH).close()
    except Exception as e:
        print(
            f"\n*** WARNING: Could not open background image '{GLOBAL_BG_IMAGE_PATH}'. Please ensure the file exists or change GLOBAL_BG_IMAGE_PATH. ***\nError: {e}")

    app = ImagePredictorApp(root)
    root.mainloop()