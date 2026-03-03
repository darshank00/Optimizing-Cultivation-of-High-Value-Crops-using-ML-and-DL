import tkinter as tk
from tkinter import filedialog, Label, Button, Canvas, Text, Scrollbar
from PIL import Image, ImageTk
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import pyttsx3  # Import the text-to-speech library

# --- Global Configurations ---
# Load the trained model
try:
    model = tf.keras.models.load_model('keras_Model.h5')
except Exception as e:
    # Use a dummy model/label list if the real files aren't found, to allow GUI development
    print(f"Error loading model: {e}")
    print("Using dummy data for development.")


    class DummyModel:
        def predict(self, processed_image):
            # Simulate a prediction result
            return np.array([[0.1, 0.7, 0.2]])


    model = DummyModel()
    label_names = ["Arecanut Healthy", "Pomegranate Blight", "Arecanut Yellow Leaf"]

# Load the label names
try:
    if 'label_names' not in locals():  # Only load if not loaded by the dummy block above
        with open('labels.txt', 'r') as f:
            label_names = [line.strip() for line in f]
except Exception as e:
    print(f"Error loading labels: {e}")
    print("Using dummy data for development.")
    label_names = ["Arecanut Healthy", "Pomegranate Blight", "Arecanut Yellow Leaf"]

input_shape = (150, 150)  # Model's expected input size


# --- Page Classes ---

class HomePage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#ffffff")

        Label(self, text="Welcome to the Disease Predictor App",
              font=("Arial", 28, "bold"), bg="#ffffff", fg="#4CAF50").pack(pady=40, padx=20)

        intro_text = (
            "This application uses a deep learning model to predict diseases in Arecanut "
            "and Pomegranate crops based on images. Navigate to the **Prediction** page to upload an image "
            "and get the analysis, including the predicted disease, confidence level, and a probability chart.\n\n"
            "Features:\n"
            "- Upload image and get instant disease prediction.\n"
            "- Confidence score for the prediction.\n"
            "- Visualization of all class probabilities.\n"
            "- Text-to-speech output for results and guidance.\n"
            "- Access to a separate fertilizer recommendation system (via the 'Get Fertilizer' button).\n\n"
            "Model Accuracy: [Insert your model's general accuracy here, e.g., 95.2%]\n"
            "Disclaimer: This tool is for informational purposes only. Always consult a certified agronomist."
        )

        text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=15, padx=15, pady=15, bd=1, relief=tk.FLAT)
        text_widget.insert(tk.END, intro_text)
        text_widget.config(state=tk.DISABLED)  # Make it read-only
        text_widget.pack(pady=20, padx=50, fill="both", expand=False)

        # Add a placeholder for an illustrative image
        # You'll need to load an image named 'crop_image.png' or similar
        try:
            # Load an actual image file or comment this out
            # self.img_placeholder = Image.open("crop_image.png")
            # self.img_placeholder = self.img_placeholder.resize((400, 200), Image.LANCZOS)
            # self.photo_placeholder = ImageTk.PhotoImage(self.img_placeholder)
            # Label(self, image=self.photo_placeholder, bg="#ffffff").pack(pady=20)
            Label(self, text="",
                  font=("Arial", 12, "italic"), fg="#888888", bg="#ffffff").pack(pady=20)

        except Exception as e:
            # Fallback if image loading fails or is commented out
            pass


class ContactPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="#ffffff")

        Label(self, text="Contact and Support",
              font=("Arial", 28, "bold"), bg="#ffffff", fg="#4CAF50").pack(pady=40, padx=20)

        contact_info = (
            "For technical support, feedback, or collaboration inquiries, please contact the development team.\n\n"
            "**Development Team:** AI Agriculture Solutions\n"
            "**Email:** support@ai-agri-solutions.com\n"
            "**Phone:** +91 98765 43210\n"
            "**Address:** Dept. of Computer Science, [Your University/Organization]\n"
            "**GitHub Repository:** [Link to your project repository]\n\n"
            "We appreciate your feedback to improve the predictor's accuracy and usability!"
        )

        Text_widget = Text(self, wrap=tk.WORD, font=("Arial", 14), bg="#f9f9f9", fg="#333333",
                           height=10, padx=15, pady=15, bd=1, relief=tk.FLAT)
        Text_widget.insert(tk.END, contact_info)
        Text_widget.config(state=tk.DISABLED)  # Make it read-only
        Text_widget.pack(pady=20, padx=50, fill="x", expand=False)


class PredictionPage(tk.Frame):
    def __init__(self, master, engine):
        super().__init__(master, bg="#ffffff", bd=2, relief="groove")
        self.engine = engine
        self.image_path = None

        # Left side for image display and upload
        self.left_frame = tk.Frame(self, bg="#ffffff", width=400)
        self.left_frame.pack(side="left", padx=20, pady=20, fill="y")
        self.left_frame.pack_propagate(False)  # Prevent frame from shrinking to content

        Label(self.left_frame, text="Disease Prediction",
              font=("Arial", 18, "bold"), bg="#ffffff", fg="#333333").pack(pady=(0, 15))

        self.image_canvas = Canvas(self.left_frame, width=300, height=300, bg="#e0e0e0", bd=2, relief="solid")
        self.image_canvas.pack(pady=10)
        self.placeholder_label = Label(self.image_canvas, text="No Image Selected\n(300x300)", font=("Arial", 12),
                                       fg="gray", bg="#e0e0e0")
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor="center")

        self.upload_button = Button(self.left_frame, text="Upload Image", command=self.upload_image,
                                    font=("Arial", 14, "bold"), bg="#2196F3", fg="white",
                                    activebackground="#1976D2", relief="raised", bd=3)  # Blue button
        self.upload_button.pack(pady=10, ipadx=10, ipady=5)

        self.predict_button = Button(self.left_frame, text="Predict Disease", command=self.predict_image,
                                     font=("Arial", 14, "bold"), bg="#FFC107", fg="black",
                                     activebackground="#FFA000", relief="raised", bd=3,
                                     state=tk.DISABLED)  # Yellow button
        self.predict_button.pack(pady=10, ipadx=10, ipady=5)

        self.fertilizer_Button = Button(self.left_frame, text="Get Fertilizer/Treatment",
                                        command=self.fertilizer,
                                        font=("Arial", 14, "bold"), bg="#4CAF50", fg="white",
                                        activebackground="#388E3C", relief="raised", bd=3)  # Green button
        self.fertilizer_Button.pack(pady=10, ipadx=10, ipady=5)

        # Right side for results
        self.right_frame = tk.Frame(self, bg="#ffffff")
        self.right_frame.pack(side="right", padx=20, pady=20, fill="both", expand=True)

        self.result_label = Label(self.right_frame, text="Prediction Result: Awaiting image...",
                                  font=("Arial", 16, "bold"), bg="#ffffff", fg="#333333")
        self.result_label.pack(pady=(0, 10), anchor="w")

        self.confidence_label = Label(self.right_frame, text="Confidence: N/A",
                                      font=("Arial", 14), bg="#ffffff", fg="#555555")
        self.confidence_label.pack(pady=(0, 20), anchor="w")

        # Matplotlib graph canvas
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.canvas_mpl = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas_widget = self.canvas_mpl.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True)
        self.ax.set_title("Prediction Probabilities")
        self.ax.set_ylabel("Probability")
        self.ax.set_xlabel("Classes")
        self.ax.tick_params(axis='x', rotation=45)
        self.fig.tight_layout()

    # --- Prediction Methods (from original code) ---
    def fertilizer(self):
        # This function runs another Python script
        os.system("python fakeProduct.py")

    def upload_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        if file_path:
            self.image_path = file_path
            img = Image.open(file_path)
            img = img.resize((300, 300), Image.LANCZOS)  # Resize for display
            self.photo = ImageTk.PhotoImage(img)
            self.image_canvas.delete("all")  # Clear previous content
            self.image_canvas.create_image(0, 0, anchor="nw", image=self.photo)
            try:
                self.placeholder_label.destroy()  # Remove placeholder text if it exists
            except:
                pass
            self.predict_button.config(state=tk.NORMAL)  # Enable predict button
            self.result_label.config(text="Prediction Result: Image loaded.")
            self.confidence_label.config(text="Confidence: Ready to predict")
            self.clear_graph()
            self.speak_text("Image uploaded. Click Predict to get the result.")

    def clear_graph(self):
        self.ax.clear()
        self.ax.set_title("Prediction Probabilities")
        self.ax.set_ylabel("Probability")
        self.ax.set_xlabel("Classes")
        self.ax.tick_params(axis='x', rotation=45)
        self.canvas_mpl.draw()

    def preprocess_image(self, image_path):
        img = Image.open(image_path).convert('RGB')  # Ensure 3 channels
        img = img.resize(input_shape, Image.LANCZOS)
        img_array = np.array(img) / 255.0  # Normalize
        img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
        return img_array

    def predict_image(self):
        if not self.image_path:
            self.speak_text("Please upload an image first.")
            return

        self.speak_text("Predicting image...")
        try:
            processed_image = self.preprocess_image(self.image_path)
            predictions = model.predict(processed_image)[0]  # Get probabilities for the single image
            predicted_class_index = np.argmax(predictions)
            confidence = predictions[predicted_class_index] * 100

            predicted_label = label_names[predicted_class_index]

            self.result_label.config(text=f"Prediction Result: {predicted_label}")
            self.confidence_label.config(text=f"Confidence: {confidence:.2f}%")

            # Update the graph
            self.ax.clear()
            colors = ['#88CCEE'] * len(label_names)  # Default color
            colors[predicted_class_index] = '#CC6677'  # Highlight predicted class in a different color

            self.ax.bar(label_names, predictions, color=colors)
            self.ax.set_title("Prediction Probabilities")
            self.ax.set_ylabel("Probability")
            self.ax.set_xlabel("Classes")
            self.ax.tick_params(axis='x', rotation=45, labelsize=10)  # Rotate labels for readability
            self.ax.set_ylim(0, 1)  # Probabilities are between 0 and 1
            self.fig.tight_layout()  # Adjust layout to prevent labels from overlapping
            self.canvas_mpl.draw()

            # Speak the result
            self.speak_text(f"The predicted object is {predicted_label} with {confidence:.2f} percent confidence.")
        except Exception as e:
            self.result_label.config(text=f"Prediction Error: {e}")
            self.confidence_label.config(text="Confidence: Error")
            self.speak_text("An error occurred during prediction.")

    def speak_text(self, text):
        # Using root.after to run the speech in the main Tkinter thread
        self.master.master.after(100, lambda: self._speak_thread_safe(text))

    def _speak_thread_safe(self, text):
        self.engine.say(text)
        self.engine.runAndWait()


# --- Main Application Class with Navigation ---
class ImagePredictorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Arecanut/Pomegranate Disease Predictor")
        self.root.geometry("1000x700")
        self.root.config(bg="#f0f0f0")  # Light grey background

        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)  # Speed of speech
        self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)

        # Dictionary to hold the different page frames
        self.pages = {}

        # --- Layout setup: Header, Navigation, Main Content ---

        # 1. Header
        self.header_frame = tk.Frame(root, bg="#4CAF50", height=60)  # Green header
        self.header_frame.pack(fill="x", pady=(0, 1))
        Label(self.header_frame, text="Arecanut and Pomegranate Disease Predictor",
              font=("Arial", 24, "bold"), bg="#4CAF50", fg="white").pack(pady=10)

        # 2. Main Container Frame (for Nav and Page)
        self.container_frame = tk.Frame(root, bg="#f0f0f0")
        self.container_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # 3. Vertical Navigation Bar (Left Side)
        self.nav_frame = tk.Frame(self.container_frame, bg="#333333", width=180)  # Dark grey for nav
        self.nav_frame.pack(side="left", fill="y", padx=(0, 10))
        self.nav_frame.pack_propagate(False)

        # Navigation Buttons
        self.create_nav_button("Home", self.show_page, "Home", 0)
        self.create_nav_button("Prediction", self.show_page, "Prediction", 1)
        self.create_nav_button("Contact", self.show_page, "Contact", 2)

        # 4. Content Area (Right Side)
        self.content_frame = tk.Frame(self.container_frame, bg="#ffffff", bd=2, relief="sunken")
        self.content_frame.pack(side="right", fill="both", expand=True)

        # 5. Initialize Pages
        self.pages["Home"] = HomePage(self.content_frame)
        self.pages["Prediction"] = PredictionPage(self.content_frame, self.engine)
        self.pages["Contact"] = ContactPage(self.content_frame)

        # Initial page view
        self.show_page("Home")

    def create_nav_button(self, text, command, page_name, row):
        """Helper to create navigation buttons."""
        button = Button(self.nav_frame, text=text,
                        command=lambda: command(page_name),
                        font=("Arial", 14), fg="white", bg="#555555",
                        activebackground="#777777", relief=tk.FLAT,
                        padx=10, pady=10)
        button.pack(fill="x", pady=5, padx=10)
        self.pages[f"button_{page_name}"] = button

    def show_page(self, page_name):
        """Brings the requested page to the front."""
        frame = self.pages[page_name]

        # Hide all pages
        for name in self.pages:
            if isinstance(self.pages[name], tk.Frame):
                self.pages[name].pack_forget()

        # Update button colors (simple visual feedback)
        for name, button in self.pages.items():
            if name.startswith("button_"):
                if name == f"button_{page_name}":
                    button.config(bg="#4CAF50")  # Highlight active button
                else:
                    button.config(bg="#555555")  # Default button color

        # Show the requested page
        frame.pack(fill="both", expand=True)

        # Speak confirmation
        self.engine.say(f"Showing {page_name} page.")
        # Running runAndWait() might block the GUI, but for simple navigation confirmation
        # after the pack_forget/pack cycle, it's often acceptable.
        # For a truly non-blocking solution, you might need a separate thread for TTS,
        # but the existing _speak_thread_safe in PredictionPage is sufficient for that page.
        # We'll use a simple `after` call here to minimize blocking.
        self.root.after(100, self.engine.runAndWait)


if __name__ == "__main__":
    root = tk.Tk()
    app = ImagePredictorApp(root)
    root.mainloop()