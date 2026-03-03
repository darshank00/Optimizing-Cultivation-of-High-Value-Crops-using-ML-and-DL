import tkinter as tk
from tkinter import filedialog, Label, Button, Canvas, Text, messagebox
# Removed PIL/ImageTk imports
import numpy as np
import tensorflow as tf
import os
import pyttsx3

# --- Global Configurations ---
# --- Removed GLOBAL_BG_IMAGE_PATH ---

# Load the trained model and labels (keeping the same error handling)
try:
    model = tf.keras.models.load_model('keras_Model.h5')
    with open('labels.txt', 'r') as f:
        label_names = [line.strip() for line in f]
except Exception as e:
    print(f"Error loading model or labels: {e}")
    print("Using dummy data for development.")


    class DummyModel:
        def predict(self, processed_image):
            return np.array([[0.1, 0.7, 0.2]])


    model = DummyModel()
    label_names = ["Arecanut Healthy", "Pomegranate Blight", "Arecanut Yellow Leaf"]

input_shape = (150, 150)

# --- Define Background Colors ---
BG_HOME = "#E0F7FA"  # Light Cyan
BG_PREDICTION = "#FFFDE7"  # Light Yellow
BG_FERTILIZER = "#E8F5E9"  # Light Green
BG_CONTACT = "#FBEFEF"  # Light Rose


# ----------------------------------------------------------------------
# --- Page Classes Inheriting Directly from tk.Frame ---
# ----------------------------------------------------------------------

class HomePage(tk.Frame):
    def __init__(self, master):
        # Set a clean solid background color
        super().__init__(master, bg=BG_HOME)

        # NOTE: Using the page's background color (BG_HOME) for Labels to match the frame
        Label(self, text="Welcome to the Disease Predictor App",
              font=("Arial", 28, "bold"), bg=BG_HOME, fg="#4CAF50").pack(pady=40, padx=20)

        intro_text = "This application uses a deep learning model to predict diseases in Arecanut and Pomegranate crops. Navigate through the tabs to upload an image for prediction, get fertilizer recommendations, or find contact information. Our goal is to assist farmers in early disease detection and management for better crop yield and health."

        # Text widget uses a contrasting off-white background
        text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333", height=15, padx=15,
                           pady=15, bd=1, relief=tk.FLAT)
        text_widget.insert(tk.END, intro_text)
        text_widget.config(state=tk.DISABLED)
        text_widget.pack(pady=20, padx=50, fill="both", expand=False)

        Label(self, text="AI-Powered Crop Health Analysis", font=("Arial", 12, "italic"), bg=BG_HOME,
              fg="#888888").pack(pady=20)


class FertilizerPage(tk.Frame):
    def __init__(self, master, app_instance):
        super().__init__(master, bg=BG_FERTILIZER)
        self.app = app_instance

        Label(self, text="Fertilizer and Treatment Recommendations",
              font=("Arial", 28, "bold"), bg=BG_FERTILIZER, fg="#4CAF50").pack(pady=40, padx=20)

        info_text = (
            "This section allows you to launch external applications for detailed fertilizer "
            "and treatment recommendations based on the predicted disease or general crop health needs.\n\n"
            "**Note:** Ensure 'fertilizerRecommadation.py' and 'yield_predictor.py' are available in the same directory."
        )

        Text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=8, padx=15, pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, info_text)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=20, fill="x", expand=False)

        self.fertilizer_button = Button(self, text="Fertilizer Recommendation 🚀",
                                        command=self.launch_fertilizer_tool, width=30,
                                        font=("Arial", 14, "bold"), bg="#FFA000", fg="black",
                                        activebackground="#FF8F00", relief="raised", bd=5,
                                        padx=10, pady=10)
        self.fertilizer_button.place(relx=0.20,rely=0.70)

        self.yield_button = Button(self, text="Yield Prediction 🚀",
                                   command=self.yield_prediction,width=30,
                                   font=("Arial", 14, "bold"), bg="#FFA000", fg="black",
                                   activebackground="#FF8F00", relief="raised", bd=5,
                                   padx=10, pady=10)
        self.yield_button.place(relx=0.50,rely=0.70)

        self.Crop_recom_button = Button(self, text="crop Recommandation 🚀",
                                   command=self.crop_recommandation,width=30,
                                   font=("Arial", 14, "bold"), bg="#FFA000", fg="black",
                                   activebackground="#FF8F00", relief="raised", bd=5,
                                   padx=10, pady=10)
        self.Crop_recom_button.place(relx=0.20,rely=0.80)

    def yield_prediction(self):
        self.app.speak_text("Launching yield prediction tool.")
        os.system("python yield_predictor.py")
        self.app.speak_text("Yield prediction tool launched.")

    def launch_fertilizer_tool(self):
        self.app.speak_text("Launching fertilizer recommendation tool.")
        os.system("python fertilizerRecommadation.py")
        self.app.speak_text("Fertilizer recommendation tool launched.")

    def crop_recommandation(self):
        self.app.speak_text("Launching crop_recommandation tool.")
        os.system("python testingCropData.py")



class ContactPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG_CONTACT)

        Label(self, text="Contact and Support",
              font=("Arial", 28, "bold"), bg=BG_CONTACT, fg="#4CAF50").pack(pady=40, padx=20)

        contact_info = "For technical support, feedback, or collaboration inquiries, please contact the development team at support@cropai.com. You can also visit our website at www.cropai.com for FAQs and more resources. We are dedicated to improving crop health and ensuring agricultural prosperity through innovative AI solutions. Your feedback is invaluable in our continuous development process."
        Text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333", height=10, padx=15,
                           pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, contact_info)
        Text_widget.config(state=tk.DISABLED)
        Text_widget.pack(pady=20, padx=50, fill="x", expand=False)


class PredictionPage(tk.Frame):
    def __init__(self, master, engine):
        # CORRECTED LINE: Removed the space and '>' symbol
        super().__init__(master, bg=BG_PREDICTION)
        self.engine = engine
        self.image_path = None

        Label(self, text="Detection disease using CNN and Yolo",
              font=("Arial", 28, "bold"), bg=BG_PREDICTION, fg="#4CAF50").pack(pady=40, padx=20)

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
        self.predictcnn_button.place(relx=0.5, rely=0.5, anchor='center')

        self.predictyolo_button = Button(self, text="Predict with Yolo", command=self.Predict_with_Yolo,
                                         font=("Arial", 14, "bold"), bg="#FFC107", fg="black", width=30,
                                         activebackground="#FFA000", relief="raised", bd=3)
        self.predictyolo_button.place(relx=0.5, rely=0.6, anchor='center')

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
# --- Main Application Class ---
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

        # 1. Header Frame (Title)
        self.header_frame = tk.Frame(root, bg="navy blue", height=60)
        self.header_frame.pack(fill="x")
        Label(self.header_frame, text="Arecanut and Pomegranate Disease Predictor",
              font=("Arial", 24, "bold"), bg="navy blue", fg="white").pack(pady=10)

        # 2. Horizontal Navigation Bar
        self.nav_frame = tk.Frame(root, bg="#333333")
        self.nav_frame.pack(fill="x", pady=(0, 10))

        self.create_nav_button("Home", "Home")
        self.create_nav_button("Prediction", "Prediction")
        self.create_nav_button("Fertilizer", "Fertilizer")
        self.create_nav_button("Contact", "Contact")

        # 3. Content Area
        self.content_frame = tk.Frame(root, bg="#ffffff", bd=2, relief="sunken")
        self.content_frame.pack(pady=0, padx=20, fill="both", expand=True)

        # 4. Initialize Pages
        self.pages["Home"] = HomePage(self.content_frame)
        self.pages["Prediction"] = PredictionPage(self.content_frame, self.engine)
        self.pages["Fertilizer"] = FertilizerPage(self.content_frame, self)
        self.pages["Contact"] = ContactPage(self.content_frame)

        self.show_page("Home")

    def create_nav_button(self, text, page_name):
        button = Button(self.nav_frame, text=text,
                        command=lambda: self.show_page(page_name),
                        font=("Arial", 14), fg="white", bg="#555555",
                        activebackground="#777777", relief=tk.FLAT,
                        padx=20, pady=5)
        button.pack(side="left", padx=5, pady=5)
        self.pages[f"button_{page_name}"] = button

    def show_page(self, page_name):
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
        frame.tkraise()

        self.engine.say(f"Showing {page_name} page.")
        self.root.after(100, self.engine.runAndWait)

    def speak_text(self, text):
        self.engine.say(text)
        self.root.after(100, self.engine.runAndWait)


if __name__ == "__main__":
    root = tk.Tk()
    app = ImagePredictorApp(root)
    root.mainloop()