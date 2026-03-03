import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import pandas as pd

# Load model
MODEL_PATH = 'crop_model.pkl'
try:
    model = joblib.load(MODEL_PATH)
except Exception as e:
    messagebox.showerror("Model Error", f"Failed to load model: {e}")
    exit()

# Sample options
options = {
    'N': list(range(0, 151, 10)),
    'P': list(range(0, 151, 10)),
    'K': list(range(0, 151, 10)),
    'temperature': [round(x, 1) for x in range(10, 41)],
    'humidity': [round(x, 1) for x in range(30, 101, 5)],
    'ph': [round(x * 0.1, 1) for x in range(40, 81)],
    'rainfall': list(range(0, 301, 20))
}

# GUI setup
root = tk.Tk()
root.title("🌱 Smart Crop Predictor")
root.geometry("500x650")
root.configure(bg="#e6f2ff")

# Style configuration
style = ttk.Style()
style.theme_use('clam')
style.configure("TCombobox", fieldbackground="#ffffff", background="#d0e0ff", foreground="#000000", padding=4)
style.configure("TButton", font=("Helvetica", 12, "bold"), padding=8)

dropdown_vars = {}
result_var = tk.StringVar()

def predict_crop():
    try:
        input_data = {feature: [var.get()] for feature, var in dropdown_vars.items()}
        df = pd.DataFrame(input_data)
        prediction = model.predict(df)
        result_var.set(f"🌾 Recommended Crop: {prediction[0]}")
    except Exception as e:
        messagebox.showerror("Prediction Error", f"Error during prediction:\n{e}")

# ---- Title ----
tk.Label(
    root,
    text="🌿 Crop Recommendation System",
    font=("Helvetica", 18, "bold"),
    bg="#e6f2ff",
    fg="#004d66"
).pack(pady=25)

# ---- Form Frame ----
form_frame = tk.Frame(root, bg="#e6f2ff")
form_frame.pack(pady=10)

for i, (feature, values) in enumerate(options.items()):
    tk.Label(
        form_frame,
        text=f"{feature.capitalize()} :",
        font=("Helvetica", 12, "bold"),
        bg="#e6f2ff",
        fg="#00334d",
        anchor="e",
        width=15
    ).grid(row=i, column=0, padx=10, pady=10, sticky="e")

    var = tk.StringVar(value=values[0])
    dropdown = ttk.Combobox(
        form_frame,
        textvariable=var,
        values=values,
        state="readonly",
        width=15,
        justify="center"
    )
    dropdown.grid(row=i, column=1, padx=10, pady=10, sticky="w")
    dropdown_vars[feature] = var

# ---- Predict Button ----
tk.Button(
    root,
    text="🔍 Predict Crop",
    command=predict_crop,
    font=("Helvetica", 13, "bold"),
    bg="#99ccff",
    fg="#00334d",
    relief=tk.RAISED,
    width=18
).pack(pady=30)

# ---- Result Label ----
tk.Label(
    root,
    textvariable=result_var,
    font=("Helvetica", 14, "bold"),
    fg="#006622",
    bg="#e6f2ff"
).pack(pady=15)

# ---- Footer ----


root.mainloop()
