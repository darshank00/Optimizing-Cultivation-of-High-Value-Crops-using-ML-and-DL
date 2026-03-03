import tkinter as tk
from tkinter import filedialog, Label, Button, Canvas, messagebox
from PIL import Image, ImageTk
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import pyttsx3 # Import the text-to-speech library
import pandas as pd
# Load the trained model
df = pd.read_csv('data.csv')
try:
    model = tf.keras.models.load_model('keras_Model.h5')
except Exception as e:
    print(f"Error loading model: {e}")
    print("Please ensure 'keras_Model.h5' is in the same directory.")
    exit()

# Load the label names
try:
    with open('labels.txt', 'r') as f:
        label_names = [line.strip() for line in f]
except Exception as e:
    print(f"Error loading labels: {e}")
    print("Please ensure 'labels.txt' is in the same directory.")
    exit()

input_shape = (150, 150) # Model's expected input size

class ImagePredictorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Predictor")
        self.root.geometry("1000x700")
        self.root.config(bg="#f0f0f0") # Light grey background

        self.image_path = None

        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150) # Speed of speech
        self.engine.setProperty('volume', 0.9) # Volume (0.0 to 1.0)

        # --- Header ---
        self.header_frame = tk.Frame(root, bg="#4CAF50", height=60) # Green header
        self.header_frame.pack(fill="x", pady=10)
        self.header_label = Label(self.header_frame, text="Arecanut and pomogranite disease Predictor",
                                  font=("Arial", 24, "bold"), bg="#4CAF50", fg="white")
        self.header_label.pack(pady=10)

        # --- Main Content Frame ---
        self.main_frame = tk.Frame(root, bg="#ffffff", bd=2, relief="groove") # White background, border
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Left side for image display and upload
        self.left_frame = tk.Frame(self.main_frame, bg="#ffffff", width=400)
        self.left_frame.pack(side="left", padx=20, pady=20, fill="y")
        self.left_frame.pack_propagate(False) # Prevent frame from shrinking to content

        self.image_canvas = Canvas(self.left_frame, width=300, height=300, bg="#e0e0e0", bd=2, relief="solid")
        self.image_canvas.pack(pady=10)
        self.placeholder_label = Label(self.image_canvas, text="No Image Selected", font=("Arial", 12), fg="gray", bg="#e0e0e0")
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor="center")

        self.upload_button = Button(self.left_frame, text="Upload Image", command=self.upload_image,
                                    font=("Arial", 14, "bold"), bg="#2196F3", fg="white",
                                    activebackground="#1976D2", relief="raised", bd=3) # Blue button
        self.upload_button.pack(pady=10, ipadx=10, ipady=5)

        self.predict_button = Button(self.left_frame, text="Predict", command=self.predict_image,
                                     font=("Arial", 14, "bold"), bg="#FFC107", fg="black",
                                     activebackground="#FFA000", relief="raised", bd=3, state=tk.DISABLED) # Yellow button
        self.predict_button.pack(pady=10, ipadx=10, ipady=5)

        self.close_button = Button(self.left_frame, text="Close",
                                   command=self.close_app,
                                   font=("Arial", 14, "bold"),
                                   bg="#F44336", fg="white",
                                   activebackground="#D32F2F",
                                   relief="raised", bd=3)
        self.close_button.pack(side="bottom", pady=20, ipadx=10, ipady=5)

        # Right side for results
        self.right_frame = tk.Frame(self.main_frame, bg="#ffffff")
        self.right_frame.pack(side="right", padx=20, pady=20, fill="both", expand=True)

        self.result_label = Label(self.right_frame, text="Prediction Result:",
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
        self.fig.tight_layout() # Adjust layout to prevent labels from overlapping

    def display_info(self, p_result):
        # Check if the food item exists in the DataFrame
        if p_result in df['name'].values:
            row = df[df['name'] == p_result].iloc[0]
            print(f"Prediction: {row['name']}")
            print(f"Recommandation: {row['info']}")
            infomessage = f"Prediction: {row['name']}\n" + f"Recommandation: {row['info']}"

            messagebox.showinfo("Recommandation", infomessage)
    def close_app(self):
        """Gracefully close the application."""
        #self.speak_text("Closing the application. Goodbye!")
        self.root.after(1000, self.root.destroy)  # Wait 1 sec before closing

    def fertilizer(self):
        os.system("python fakeProduct.py")
    def upload_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        if file_path:
            self.image_path = file_path
            img = Image.open(file_path)
            img = img.resize((300, 300), Image.LANCZOS) # Resize for display
            self.photo = ImageTk.PhotoImage(img)
            self.image_canvas.delete("all") # Clear previous content
            self.image_canvas.create_image(0, 0, anchor="nw", image=self.photo)
            self.placeholder_label.destroy() # Remove placeholder text
            self.predict_button.config(state=tk.NORMAL) # Enable predict button
            self.result_label.config(text="Prediction Result:")
            self.confidence_label.config(text="Confidence: N/A")
            self.clear_graph()
            #self.speak_text("Image uploaded. Click Predict to get the result.")

    def clear_graph(self):
        self.ax.clear()
        self.ax.set_title("Prediction Probabilities")
        self.ax.set_ylabel("Probability")
        self.ax.set_xlabel("Classes")
        self.ax.tick_params(axis='x', rotation=45)
        self.canvas_mpl.draw()

    def preprocess_image(self, image_path):
        img = Image.open(image_path).convert('RGB') # Ensure 3 channels
        img = img.resize(input_shape, Image.LANCZOS)
        img_array = np.array(img) / 255.0 # Normalize
        img_array = np.expand_dims(img_array, axis=0) # Add batch dimension
        return img_array

    def predict_image(self):
        if not self.image_path:
            #self.speak_text("Please upload an image first.")
            return

        #self.speak_text("Predicting image...")
        processed_image = self.preprocess_image(self.image_path)
        predictions = model.predict(processed_image)[0] # Get probabilities for the single image
        predicted_class_index = np.argmax(predictions)
        confidence = predictions[predicted_class_index] * 100

        predicted_label = label_names[predicted_class_index]

        self.result_label.config(text=f"Prediction Result: {predicted_label}")
        self.confidence_label.config(text=f"Confidence: {confidence:.2f}%")



        # Update the graph
        self.ax.clear()
        colors = ['#88CCEE'] * len(label_names) # Default color
        colors[predicted_class_index] = '#CC6677' # Highlight predicted class in a different color

        self.ax.bar(label_names, predictions, color=colors)
        self.ax.set_title("Prediction Probabilities")
        self.ax.set_ylabel("Probability")
        self.ax.set_xlabel("Classes")
        self.ax.tick_params(axis='x', rotation=45, labelsize=10) # Rotate labels for readability
        self.ax.set_ylim(0, 1) # Probabilities are between 0 and 1
        self.fig.tight_layout() # Adjust layout to prevent labels from overlapping
        self.canvas_mpl.draw()

        # Speak the result
        #self.speak_text(f"The predicted object is {predicted_label} with {confidence:.2f} percent confidence.")
        self.display_info(predicted_label)
    '''    
    def speak_text(self, text):
        # Using root.after to run the speech in the main Tkinter thread
        # This prevents the GUI from freezing during speech
        self.root.after(100, lambda: self._speak_thread_safe(text))
    
    def _speak_thread_safe(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

'''


if __name__ == "__main__":
    root = tk.Tk()
    app = ImagePredictorApp(root)
    root.mainloop()