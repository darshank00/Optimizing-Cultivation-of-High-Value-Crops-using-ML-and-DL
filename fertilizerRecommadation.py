import tkinter as tk
from tkinter import ttk, scrolledtext

class FertilizerRecommenderApp:
    def __init__(self, master):
        self.master = master
        master.title("Fertilizer Recommendation")
        master.geometry("1200x600") # Adjust window size as needed

        # --- 1. Data: Fertilizer Recommendations ---
        self.recommendations = self.get_recommendations_data()

        # --- GUI Elements ---
        self.create_widgets()

    def get_recommendations_data(self):
        """Returns a dictionary containing fertilizer recommendations."""
        return {
            "Arecanut": {
                "title": "Arecanut (Areca Palm) Fertilizer Recommendations 🌴",
                "text": """
Fertilizer Recommendation System
Arecanut Fertilizers
1. Urea
    - Components: Nitrogen (46%)
    - Benefits: Promotes leaf growth, increases yield, and improves nut quality
    - Recommended dose: 217 grams per plant for mature palms
2. Rock Phosphate
    - Components: Phosphorus (varies depending on source)
    - Benefits: Enhances root development, improves nutrient uptake, and increases resistance to disease
    - Recommended dose: 222 grams per plant for mature palms
3. Muriate of Potash
    - Components: Potassium (60%)
    - Benefits: Improves overall plant health, increases yield, and enhances nut quality
    - Recommended dose: 233 grams per plant for mature palms
4. Organic Manures
    - Components: Varies depending on source (e.g., green leaf compost, farmyard manure)
    - Benefits: Improves soil structure, increases beneficial microbial activity, and promotes sustainable agriculture
    - Recommended dose: 12 kg/plant/year
For Arecanut:
- Urea (46% Nitrogen): Promotes leaf growth, increases yield, and improves nut quality
- Rock Phosphate (Phosphorus): Enhances root development, improves nutrient uptake, and increases resistance to disease
- Muriate of Potash (60% Potassium): Improves overall plant health, increases yield, and enhances nut quality
- Organic Manures: Improves soil structure, increases beneficial microbial activity, and promotes sustainable agriculture

"""
            },
            "Pomegranate": {
                "title": "Pomegranate Fertilizer Recommendations 🍎",
                "text": """
Pomegranate Fertilizers
1. Down to Earth Organic Fruit Tree Fertilizer Mix 6-2-4
    - Components: NPK (6-2-4)
    - Benefits: Promotes fruit growth, improves yield, and enhances soil health
2. Miracle-Gro Fruit & Citrus Plant Food Spikes 15-5-10
    - Components: NPK (15-5-10)
    - Benefits: Provides essential nutrients, promotes fruiting, and supports overall plant health
3. Ammonium Sulfate
    - Components: Nitrogen (21%), Sulfur (24%)
    - Benefits: Promotes plant growth, improves yield, and enhances nutrient uptake
4. Balanced Fertilizers
    - Components: NPK (varies depending on ratio, e.g., 10-10-10)
    - Benefits: Provides essential nutrients, promotes overall plant growth, and supports fruit production
For Pomegranate:
- Down to Earth Organic Fruit Tree Fertilizer Mix 6-2-4: Promotes fruit growth, improves yield, and enhances soil health
- Miracle-Gro Fruit & Citrus Plant Food Spikes 15-5-10: Provides essential nutrients, promotes fruiting, and supports overall plant health
- Ammonium Sulfate (21% Nitrogen, 24% Sulfur): Promotes plant growth, improves yield, and enhances nutrient uptake
- Balanced Fertilizers (NPK): Provides essential nutrients, promotes overall plant growth, and supports fruit production

"""
            }
        }

    def create_widgets(self):
        """Creates and arranges the GUI elements."""
        # --- Frame for Crop Selection ---
        selection_frame = ttk.LabelFrame(self.master, text="Select Crop", padding="10 10 10 10")
        selection_frame.pack(pady=10, padx=10, fill="x")

        ttk.Label(selection_frame, text="Choose a Crop:").grid(row=0, column=0, padx=5, pady=5, sticky='w')

        self.crop_selection = tk.StringVar()
        self.crop_dropdown = ttk.Combobox(
            selection_frame,
            textvariable=self.crop_selection,
            values=list(self.recommendations.keys()), # Get crop names from data
            state="readonly",
            width=25
        )
        self.crop_dropdown.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        self.crop_dropdown.set(list(self.recommendations.keys())[0]) # Set default selection

        self.show_button = ttk.Button(selection_frame, text="Show Recommendation", command=self.display_recommendation)
        self.show_button.grid(row=0, column=2, padx=10, pady=5)

        # Configure column weights for resizing
        selection_frame.grid_columnconfigure(1, weight=1)

        # --- Frame for Recommendation Display ---
        recommendation_frame = ttk.LabelFrame(self.master, text="Fertilizer Recommendation", padding="10 10 10 10")
        recommendation_frame.pack(pady=10, padx=10, fill="both", expand=True)

        self.recommendation_text = scrolledtext.ScrolledText(
            recommendation_frame,
            wrap=tk.WORD, # Wrap lines at word breaks
            font=("Consolas", 10), # Use a monospaced font for tables
            width=70, # Initial width
            height=20 # Initial height
        )
        self.recommendation_text.pack(fill="both", expand=True)
        self.recommendation_text.insert(tk.END, "Select a crop and click 'Show Recommendation' to view fertilizer details.")
        self.recommendation_text.config(state=tk.DISABLED) # Make it read-only

    def display_recommendation(self):
        """Displays the fertilizer recommendation for the selected crop."""
        selected_crop = self.crop_selection.get()
        if selected_crop in self.recommendations:
            data = self.recommendations[selected_crop]
            title = data["title"]
            text_content = data["text"]

            self.recommendation_text.config(state=tk.NORMAL) # Enable editing
            self.recommendation_text.delete(1.0, tk.END) # Clear previous content
            self.recommendation_text.insert(tk.END, f"{title}\n{'='*len(title)}\n\n")
            self.recommendation_text.insert(tk.END, text_content)
            self.recommendation_text.config(state=tk.DISABLED) # Disable editing again
        else:
            self.messagebox.showwarning("No Data", f"No recommendation found for {selected_crop}.")
            self.recommendation_text.config(state=tk.NORMAL)
            self.recommendation_text.delete(1.0, tk.END)
            self.recommendation_text.insert(tk.END, "Please select a valid crop from the dropdown.")
            self.recommendation_text.config(state=tk.DISABLED)

# --- Main Application Loop ---
if __name__ == "__main__":
    root = tk.Tk()
    app = FertilizerRecommenderApp(root)
    root.mainloop()