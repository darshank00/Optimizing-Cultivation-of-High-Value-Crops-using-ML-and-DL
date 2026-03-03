import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from tkinter import Canvas

CSV_FILE = "users.csv"

# ---------- Utility Functions ----------
def save_user_to_csv(username, password):
    with open(CSV_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([username, password])

def validate_user_from_csv(username, password):
    if not os.path.exists(CSV_FILE):
        return False
    with open(CSV_FILE, mode='r') as file:
        reader = csv.reader(file)
        for row in reader:
            if row == [username, password]:
                return True
    return False

# ---------- Gradient Background ----------
class GradientFrame(Canvas):
    def __init__(self, parent, color1, color2, **kwargs):
        super().__init__(parent, **kwargs)
        self.color1 = color1
        self.color2 = color2
        self.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        self.delete("gradient")
        width = self.winfo_width()
        height = self.winfo_height()
        limit = height
        (r1, g1, b1) = self.winfo_rgb(self.color1)
        (r2, g2, b2) = self.winfo_rgb(self.color2)
        r_ratio = float(r2 - r1) / limit
        g_ratio = float(g2 - g1) / limit
        b_ratio = float(b2 - b1) / limit

        for i in range(limit):
            nr = int(r1 + (r_ratio * i))
            ng = int(g1 + (g_ratio * i))
            nb = int(b1 + (b_ratio * i))
            color = "#%04x%04x%04x" % (nr, ng, nb)
            self.create_line(0, i, width, i, tags=("gradient",), fill=color)
        self.lower("gradient")

# ---------- Main App ----------
class AuthApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("✨ Colorful Auth System ✨")
        self.geometry("500x450")
        self.resizable(False, False)

        self.login_frame = LoginFrame(self)
        self.register_frame = RegisterFrame(self)

        self.login_frame.pack(fill="both", expand=True)

    def switch_to_register(self):
        self.login_frame.pack_forget()
        self.register_frame.pack(fill="both", expand=True)

    def switch_to_login(self):
        self.register_frame.pack_forget()
        self.login_frame.pack(fill="both", expand=True)

# ---------- Login Frame ----------
class LoginFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.bg = GradientFrame(self, "#74EBD5", "#9FACE6")
        self.bg.pack(fill="both", expand=True)
        self.master = master
        self.create_widgets()

    def create_widgets(self):
        container = tk.Frame(self.bg, bg="#ffffff", bd=0, relief="ridge")
        container.place(relx=0.5, rely=0.5, anchor="center", width=340, height=320)

        tk.Label(container, text="🔐 Login", font=("Poppins", 20, "bold"), bg="#ffffff", fg="#333").pack(pady=20)

        self.username = ttk.Entry(container, width=30)
        self.username.pack(pady=10)
        self.username.insert(0, "Username")

        self.password = ttk.Entry(container, width=30, show="*")
        self.password.pack(pady=10)
        self.password.insert(0, "Password")

        style = ttk.Style()
        style.configure("TButton", font=("Poppins", 10, "bold"), padding=6)

        ttk.Button(container, text="Login", command=self.login_user).pack(pady=10)
        ttk.Button(container, text="Go to Register", command=self.master.switch_to_register).pack(pady=5)

    def login_user(self):
        user = self.username.get()
        pwd = self.password.get()
        if validate_user_from_csv(user, pwd):
            messagebox.showinfo("Login", "✅ Login Successful!")
            self.master.destroy()
            os.system("python index2.py")
        else:
            messagebox.showerror("Login", "❌ Invalid credentials")

# ---------- Register Frame ----------
class RegisterFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.bg = GradientFrame(self, "#FFDEE9", "#B5FFFC")
        self.bg.pack(fill="both", expand=True)
        self.master = master
        self.create_widgets()

    def create_widgets(self):
        container = tk.Frame(self.bg, bg="#ffffff", bd=0, relief="ridge")
        container.place(relx=0.5, rely=0.5, anchor="center", width=340, height=320)

        tk.Label(container, text="📝 Register", font=("Poppins", 20, "bold"), bg="#ffffff", fg="#333").pack(pady=20)

        self.new_user = ttk.Entry(container, width=30)
        self.new_user.pack(pady=10)
        self.new_user.insert(0, "New Username")

        self.new_pwd = ttk.Entry(container, width=30, show="*")
        self.new_pwd.pack(pady=10)
        self.new_pwd.insert(0, "New Password")

        ttk.Button(container, text="Register", command=self.register_user).pack(pady=10)
        ttk.Button(container, text="Back to Login", command=self.master.switch_to_login).pack(pady=5)

    def register_user(self):
        user = self.new_user.get()
        pwd = self.new_pwd.get()
        if user and pwd:
            save_user_to_csv(user, pwd)
            messagebox.showinfo("Register", f"🎉 User '{user}' registered successfully!")
            self.master.switch_to_login()
        else:
            messagebox.showwarning("Register", "⚠️ Please fill all fields")

# ---------- Run App ----------
if __name__ == "__main__":
    app = AuthApp()
    app.mainloop()
