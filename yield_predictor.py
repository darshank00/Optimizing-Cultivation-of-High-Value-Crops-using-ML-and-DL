import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import numpy as np

# --- 1. Load Data and Train Model ---

FILE_NAME = 'yielddataset.csv'
TARGET_COLUMN = 'ExpectedYield'  # target columien

def load_data_and_train_model():
    """Loads dataset, encodes categorical columns, trains model, prepares dropdowns."""
    try:
        # Load the dataset
        df = pd.read_csv(FILE_NAME)

        # Define features and target
        feature_columns = ['N', 'P', 'K', 'pH', 'Rainfall', 'Temperature', 'Crop', 'State', 'SoilType']

        # Verify all columns exist
        if not all(col in df.columns for col in feature_columns + [TARGET_COLUMN]):
            missing = [col for col in feature_columns + [TARGET_COLUMN] if col not in df.columns]
            raise ValueError(f"Missing required columns: {missing}")

        # Label encode categorical features
        label_encoders = {}
        for col in ['Crop', 'State', 'SoilType']:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            label_encoders[col] = le

        # Split into features and target
        X = df[feature_columns]
        y = df[TARGET_COLUMN]

        # Train a RandomForestRegressor
        model = RandomForestRegressor(n_estimators=200, random_state=42, max_depth=12)
        model.fit(X, y)

        # Dropdown values for each feature
        dropdown_values = {}
        for col in feature_columns:
            if col in ['Crop', 'State', 'SoilType']:
                unique_vals = df[col].unique()
                # Convert back to original labels for dropdown display
                dropdown_values[col] = label_encoders[col].inverse_transform(unique_vals)
                dropdown_values[col] = sorted(list(dropdown_values[col]))
            else:
                unique_vals = sorted(list(set(round(v, 2) for v in df[col].unique())))
                dropdown_values[col] = [str(v) for v in unique_vals]

        return model, dropdown_values, feature_columns, label_encoders

    except FileNotFoundError:
        messagebox.showerror("Error", f"File not found: {FILE_NAME}")
        exit()
    except Exception as e:
        messagebox.showerror("Error", f"Error loading or training model: {e}")
        exit()

# Train the model
model, dropdown_options, FEATURE_COLUMNS, LABEL_ENCODERS = load_data_and_train_model()


# --- 2. Tkinter Application Class ---

class YieldPredictorApp:
    def __init__(self, master, model, dropdown_options, feature_cols, label_encoders):
        self.master = master
        master.title("Crop Yield Predictor (Arecanut & Pomegranate)")
        master.geometry("550x600")

        self.model = model
        self.feature_cols = feature_cols
        self.label_encoders = label_encoders
        self.input_vars = {}

        ttk.Label(master, text="🌾 Crop Yield Prediction System", font=('Arial', 16, 'bold')).pack(pady=10)

        # Input Frame
        self.input_frame = ttk.Frame(master, padding="15 15 15 15")
        self.input_frame.pack(pady=10)

        # Create dropdowns for each feature
        for i, col in enumerate(feature_cols):
            ttk.Label(self.input_frame, text=f"{col}:").grid(row=i, column=0, sticky='w', pady=6, padx=5)

            var = tk.StringVar()
            self.input_vars[col] = var

            combo = ttk.Combobox(
                self.input_frame,
                textvariable=var,
                values=dropdown_options[col],
                state='readonly',
                width=25
            )
            combo.grid(row=i, column=1, padx=10)
            combo.set(dropdown_options[col][0])

        # Predict button
        ttk.Button(master, text="Predict Yield", command=self.predict_yield).pack(pady=15)

        # Result label
        self.result_label = ttk.Label(master, text="Result: ", font=('Arial', 12, 'bold'))
        self.result_label.pack(pady=10)

    def predict_yield(self):
        try:
            input_values = []
            for col in self.feature_cols:
                val = self.input_vars[col].get()
                if col in ['Crop', 'State', 'SoilType']:
                    # Encode categorical inputs
                    val = self.label_encoders[col].transform([val])[0]
                else:
                    val = float(val)
                input_values.append(val)

            # Create input DataFrame
            input_df = pd.DataFrame([input_values], columns=self.feature_cols)

            # Predict yield
            predicted_yield = self.model.predict(input_df)[0]
            yield_str = f"{predicted_yield:.2f} Tonnes/ha"

            # Classify yield level
            if predicted_yield < 4.0:
                msg = f"LESS YIELD 😟\nPredicted: {yield_str}"
                messagebox.showerror("Prediction Result", msg)
                self.result_label.config(text=f"Result: Less Yield ({yield_str})")
            elif 4.0 <= predicted_yield < 6.0:
                msg = f"AVERAGE YIELD 👍\nPredicted: {yield_str}"
                messagebox.showwarning("Prediction Result", msg)
                self.result_label.config(text=f"Result: Average Yield ({yield_str})")
            else:
                msg = f"GOOD YIELD ✅\nPredicted: {yield_str}"
                messagebox.showinfo("Prediction Result", msg)
                self.result_label.config(text=f"Result: Good Yield ({yield_str})")

        except Exception as e:
            messagebox.showerror("Error", f"Error during prediction: {e}")


# --- 3. Run App ---

if __name__ == "__main__":
    root = tk.Tk()
    app = YieldPredictorApp(root, model, dropdown_options, FEATURE_COLUMNS, LABEL_ENCODERS)
    root.mainloop()
