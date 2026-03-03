import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd

# Load dataset
df = pd.read_csv("fertilizers.csv")

# Normalize dataframe (convert everything to string & strip spaces)
df = df.astype(str).apply(lambda x: x.str.strip())

# Columns to verify
columns = ["Fertilizer Name", "Type", "NPK Ratio", "N", "P", "K",
           "Unit_Price", "Stock_Quantity", "Form", "Manufacturer"]

# Create main window
root = tk.Tk()
root.title("Fertilizer Verification System")
root.geometry("650x550")

# Store dropdown widgets
dropdowns = {}

# Create dropdowns
for i, col in enumerate(columns):
    label = tk.Label(root, text=col, font=("Arial", 10, "bold"))
    label.grid(row=i, column=0, padx=10, pady=5, sticky="w")

    values = sorted(df[col].unique().tolist())  # unique values as list
    combo = ttk.Combobox(root, values=values, state="readonly", width=45)
    combo.grid(row=i, column=1, padx=10, pady=5)
    dropdowns[col] = combo

# Check authenticity
def submit():
    selected_values = {col: dropdowns[col].get().strip() for col in columns}

    # Convert to DataFrame row for easier comparison
    mask = (df[columns] == pd.Series(selected_values)).all(axis=1)

    if mask.any():
        messagebox.showinfo("Result", "✅ Original Product Found")
    else:
        messagebox.showwarning("Result", "❌ Fake Product Detected")

# Buttons
submit_btn = tk.Button(root, text="Submit", command=submit,
                       bg="green", fg="white", font=("Arial", 12, "bold"))
submit_btn.grid(row=len(columns), column=0, columnspan=2, pady=20)

root.mainloop()
