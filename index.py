import tkinter as tk
from tkinter import filedialog, Label, Button, Canvas, Text
from PIL import Image, ImageTk
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import pyttsx3  # Import the text-to-speech library

# --- Global Configurations ---
# Load the trained model and labels (keeping the same error handling)
try:
    model = tf.keras.models.load_model('keras_Model.h5')
except Exception as e:
    print(f"Error loading model: {e}")
    print("Using dummy data for development.")


    class DummyModel:
        def predict(self, processed_image):
            return np.array([[0.1, 0.7, 0.2]])


    model = DummyModel()
    label_names = ["Arecanut Healthy", "Pomegranate Blight", "Arecanut Yellow Leaf"]

try:
    if 'label_names' not in locals():
        with open('labels.txt', 'r') as f:
            label_names = [line.strip() for line in f]
except Exception as e:
    print(f"Error loading labels: {e}")
    print("Using dummy data for development.")
    label_names = ["Arecanut Healthy", "Pomegranate Blight", "Arecanut Yellow Leaf"]

input_shape = (150, 150)  # Model's expected input size


# --- New Page Class for Fertilizer/Treatment ---

class FertilizerPage(tk.Frame):
    def __init__(self, master, app_instance):
        super().__init__(master, bg="#ffffff")
        self.app = app_instance  # Allows access to speak_text

        Label(self, text="Fertilizer and Treatment Recommendations",
              font=("Arial", 28, "bold"), bg="#ffffff", fg="#4CAF50").pack(pady=40, padx=20)

        info_text = (
            "This section allows you to launch the external application for detailed fertilizer "
            "and treatment recommendations based on the predicted disease or general crop health needs.\n\n"
            "**Note:** Ensure 'fakeProduct.py' (your external script) is available in the same directory."
        )

        Text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=8, padx=15, pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, info_text)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=20, fill="x", expand=False)

        # The main button to launch the external script
        self.launch_button = Button(self, text="fertilizer Recommadation 🚀",
                                    command=self.launch_fertilizer_tool,
                                    font=("Arial", 16, "bold"), bg="#FFA000", fg="black",
                                    activebackground="#FF8F00", relief="raised", bd=5,
                                    padx=20, pady=10)
        self.launch_button.pack(pady=10)
        self.launch_button = Button(self, text="Yield Prediction 🚀",
                                    command=self.yieldPredciton,
                                    font=("Arial", 16, "bold"), bg="#FFA000", fg="black",
                                    activebackground="#FF8F00", relief="raised", bd=5,
                                    padx=20, pady=10)
        self.launch_button.pack(pady=10)

    def yieldPredciton(self):
        """Execute the external fertilizer script."""
        #self.app.speak_text("Launching external fertilizer tool.")
        # Your original command to run the external script
        os.system("python yield_predictor.py")
        self.app.speak_text("External fertilizer tool launched.")

    def launch_fertilizer_tool(self):
        """Execute the external fertilizer script."""
        #self.app.speak_text("Launching external fertilizer tool.")
        # Your original command to run the external script
        os.system("python fertilizerRecommadation.py")
        self.app.speak_text("External fertilizer tool launched.")
# ----------------------------------------------------------------------
# --- Unchanged Page Classes (for brevity, keeping the same logic) ---
# ----------------------------------------------------------------------

class HomePage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#ffffff")
        Label(self, text="Welcome to the Disease Predictor App",
              font=("Arial", 28, "bold"), bg="#ffffff", fg="#4CAF50").pack(pady=40, padx=20)
        intro_text = "This application uses a deep learning model to predict diseases in Arecanut and Pomegranate crops..."  # Snipped for brevity
        text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333", height=15, padx=15,
                           pady=15, bd=1, relief=tk.FLAT)
        text_widget.insert(tk.END, intro_text)
        text_widget.config(state=tk.DISABLED)
        text_widget.pack(pady=20, padx=50, fill="both", expand=False)
        Label(self, text="AI-Powered Crop Health Analysis", font=("Arial", 12, "italic"), fg="#888888",
              bg="#ffffff").pack(pady=20)


class ContactPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#ffffff")
        Label(self, text="Contact and Support",
              font=("Arial", 28, "bold"), bg="#ffffff", fg="#4CAF50").pack(pady=40, padx=20)
        contact_info = "For technical support, feedback, or collaboration inquiries, please contact the development team..."  # Snipped for brevity
        Text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333", height=10, padx=15,
                           pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, contact_info)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=50, fill="x", expand=False)


class PredictionPage(tk.Frame):
    def __init__(self, master, engine):
        super().__init__(master, bg="#ffffff", bd=2, relief="groove")
        self.engine = engine
        self.image_path = None
        # ... [UI setup remains the same, but the fertilizer button is REMOVED] ...



        Label(self, text="Detection disease using CNN and Yolo",
              font=("Arial", 28, "bold"), bg="#ffffff", fg="#4CAF50").pack(pady=40, padx=20)

        info_text = (
            "YOLO (You Only Look Once) and CNNs (Convolutional Neural Networks) are used for disease detection "
            "by combining CNNs' ability to extract visual features with YOLO's real-time object detection capabilities. "
            "CNNs identify and classify diseases from images, while YOLO draws bounding boxes around the detected diseased areas for localization .\n\n"
            "**Note:** click your option to detect image based on CNN and Yolo."
        )

        Text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=8, padx=15, pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, info_text)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=20, fill="x", expand=False)

        self.predictcnn_button = Button(self, text="Predict with CNN", command=self.Predict_with_CNN,
                                    font=("Arial", 14, "bold"), bg="#2196F3", fg="white", width=30,
                                    activebackground="#1976D2", relief="raised", bd=3)
        self.predictcnn_button.place(relx=0.40,rely=0.50)

        self.predictyolo_button = Button(self, text="Predict with Yolo", command=self.Predict_with_Yolo,
                                     font=("Arial", 14, "bold"), bg="#FFC107", fg="black",width=30,
                                     activebackground="#FFA000", relief="raised", bd=3)
        self.predictyolo_button.place(relx=0.40,rely=0.60)



        # Removed the fertilizer_Button from here





    # NOTE: The self.fertilizer() method is now removed from this class.
    # ... [Rest of PredictionPage methods (upload, clear_graph, preprocess, predict, speak) remain the same] ...

    def Predict_with_CNN(self):
        os.system("python gui.py")

    def Predict_with_Yolo(self):
        os.system("python yologui2.py")





    def speak_text(self, text):
        self.master.master.after(100, lambda: self._speak_thread_safe(text))

    def _speak_thread_safe(self, text):
        self.engine.say(text)
        self.engine.runAndWait()


# ----------------------------------------------------------------------
# --- Main Application Class with Horizontal Navigation Update ---
# ----------------------------------------------------------------------
class ImagePredictorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Arecanut/Pomegranate Disease Predictor")
        self.root.geometry("1000x700")
        self.root.config(bg="#f0f0f0")

        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 0.9)

        self.pages = {}

        # 1. Header Frame (Title)
        self.header_frame = tk.Frame(root, bg="navy blue", height=60)
        self.header_frame.pack(fill="x")
        Label(self.header_frame, text="Arecanut and Pomegranate Disease Predictor",
              font=("Arial", 24, "bold"), bg="navy blue", fg="white").pack(pady=10)

        # 2. Horizontal Navigation Bar
        self.nav_frame = tk.Frame(root, bg="#333333")
        self.nav_frame.pack(fill="x", pady=(0, 10))

        # Navigation Buttons - NOW INCLUDES "Fertilizer"
        self.create_nav_button("Home", "Home")
        self.create_nav_button("Prediction", "Prediction")
        self.create_nav_button("Fertilizer", "Fertilizer")  # New Tab
        self.create_nav_button("Contact", "Contact")

        # 3. Content Area (Below the Nav Bar)
        self.content_frame = tk.Frame(root, bg="#ffffff", bd=2, relief="sunken")
        self.content_frame.pack(pady=0, padx=20, fill="both", expand=True)

        # 4. Initialize Pages
        self.pages["Home"] = HomePage(self.content_frame)
        self.pages["Prediction"] = PredictionPage(self.content_frame, self.engine)
        self.pages["Fertilizer"] = FertilizerPage(self.content_frame, self)  # Pass self for speak_text
        self.pages["Contact"] = ContactPage(self.content_frame)

        self.show_page("Home")

    def create_nav_button(self, text, page_name):
        """Helper to create navigation buttons, packed to the left for horizontal layout."""
        button = Button(self.nav_frame, text=text,
                        command=lambda: self.show_page(page_name),
                        font=("Arial", 14), fg="white", bg="#555555",
                        activebackground="#777777", relief=tk.FLAT,
                        padx=20, pady=5)
        button.pack(side="left", padx=5, pady=5)
        self.pages[f"button_{page_name}"] = button

    def show_page(self, page_name):
        """Brings the requested page to the front and updates button highlighting."""
        frame = self.pages[page_name]

        for name in self.pages:
            if isinstance(self.pages[name], tk.Frame):
                self.pages[name].pack_forget()

        for name, button in self.pages.items():
            if name.startswith("button_"):
                if name == f"button_{page_name}":
                    button.config(bg="blue")
                else:
                    button.config(bg="#555555")

        frame.pack(fill="both", expand=True)

        self.engine.say(f"Showing {page_name} page.")
        self.root.after(100, self.engine.runAndWait)

    def speak_text(self, text):
        """Allows child pages (like FertilizerPage) to access TTS."""
        self.engine.say(text)
        self.root.after(100, self.engine.runAndWait)


if __name__ == "__main__":
    root = tk.Tk()
    app = ImagePredictorApp(root)
    root.geometry("1500x800")
    root.mainloop()