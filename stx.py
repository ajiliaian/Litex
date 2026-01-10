import tkinter as tk
from tkinter import ttk, messagebox
import json
import hashlib
from datetime import datetime, timedelta
import re

class PhoneUsageLimiter:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Phone Usage Controller")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f2f5")

        self.current_user = None
        self.users = {}
        self.limits = {}

        self.phone_apps = [
            "Instagram","Facebook","WhatsApp","TikTok","YouTube",
            "Snapchat","Telegram","Discord","Netflix","Spotify"
        ]

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        self.login_tab = tk.Frame(self.notebook, bg="white")
        self.signup_tab = tk.Frame(self.notebook, bg="white")
        self.limits_tab = tk.Frame(self.notebook, bg="white")
        self.dashboard_tab = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.login_tab, text="Login")
        self.notebook.add(self.signup_tab, text="Sign Up")
        self.notebook.add(self.limits_tab, text="Limits")
        self.notebook.add(self.dashboard_tab, text="Dashboard")

        self.create_login()
        self.create_signup()

    def create_login(self):
        tk.Label(self.login_tab,text="Login",font=("Arial",20),bg="white").pack(pady=20)
        self.login_user=tk.Entry(self.login_tab,font=("Arial",12))
        self.login_user.pack(pady=10)
        self.login_pass=tk.Entry(self.login_tab,show="*",font=("Arial",12))
        self.login_pass.pack(pady=10)
        tk.Button(self.login_tab,text="Login",command=self.login,bg="#3498db",fg="white").pack(pady=20)

    def create_signup(self):
        tk.Label(self.signup_tab,text="Create Account",font=("Arial",20),bg="white").pack(pady=20)
        self.signup_user=tk.Entry(self.signup_tab,font=("Arial",12))
        self.signup_user.pack(pady=10)
        self.signup_user.bind("<KeyRelease>",self.username_suggestion)

        self.signup_pass=tk.Entry(self.signup_tab,show="*",font=("Arial",12))
        self.signup_pass.pack(pady=10)

        self.signup_confirm=tk.Entry(self.signup_tab,show="*",font=("Arial",12))
        self.signup_confirm.pack(pady=10)

        self.suggest_label=tk.Label(self.signup_tab,text="",bg="white",fg="#3498db")
        self.suggest_label.pack()

        tk.Button(self.signup_tab,text="Sign Up",command=self.signup,bg="#2ecc71",fg="white").pack(pady=20)

    def username_suggestion(self,event):
        name=self.signup_user.get()
        if len(name)>=3:
            self.suggest_label.config(text=f"{name}_01  {name}_dev  real_{name}")
        else:
            self.suggest_label.config(text="")

    def hash_password(self,password):
        return hashlib.sha256(password.encode()).hexdigest()

    def load_data(self):
        try:
            self.users=json.load(open("users.json"))
        except:
            self.users={}
        try:
            self.limits=json.load(open("limits.json"))
        except:
            self.limits={}

    def save_data(self):
        json.dump(self.users,open("users.json","w"),indent=2)
        json.dump(self.limits,open("limits.json","w"),indent=2)

    def signup(self):
        u=self.signup_user.get()
        p=self.signup_pass.get()
        c=self.signup_confirm.get()
        if u in self.users or p!=c or len(p)<8:
            messagebox.showerror("Error","Invalid data")
            return
        self.users[u]={"password":self.hash_password(p)}
        self.save_data()
        messagebox.showinfo("Success","Account created")
        self.notebook.select(0)

    def login(self):
        u=self.login_user.get()
        p=self.login_pass.get()
        if u not in self.users:
            messagebox.showerror("Error","User not found")
            return
        if self.is_blocked(u):
            messagebox.showerror("Blocked","Access is blocked due to limit")
            return
        if self.users[u]["password"]==self.hash_password(p):
            self.current_user=u
            self.open_limits()
        else:
            messagebox.showerror("Error","Wrong password")

    def open_limits(self):
        for w in self.limits_tab.winfo_children():
            w.destroy()

        tk.Label(self.limits_tab,text="Set Limits",font=("Arial",18),bg="white").pack(pady=20)

        self.daily=tk.StringVar(value="2")
        self.weekly=tk.StringVar(value="10")
        self.monthly=tk.StringVar(value="40")

        tk.Entry(self.limits_tab,textvariable=self.daily).pack(pady=5)
        tk.Entry(self.limits_tab,textvariable=self.weekly).pack(pady=5)
        tk.Entry(self.limits_tab,textvariable=self.monthly).pack(pady=5)

        tk.Button(self.limits_tab,text="Save Limits",command=self.save_limits,bg="#27ae60",fg="white").pack(pady=20)
        self.notebook.select(2)

    def save_limits(self):
        self.limits[self.current_user]={
            "daily":float(self.daily.get()),
            "weekly":float(self.weekly.get()),
            "monthly":float(self.monthly.get()),
            "used":0,
            "blocked_until":None
        }
        self.save_data()
        self.open_dashboard()

    def is_blocked(self,user):
        if user not in self.limits:
            return False
        b=self.limits[user].get("blocked_until")
        if not b:
            return False
        return datetime.now()<datetime.strptime(b,"%Y-%m-%d %H:%M:%S")

    def apply_block(self,days):
        self.limits[self.current_user]["blocked_until"]=(datetime.now()+timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        self.save_data()

    def open_dashboard(self):
        for w in self.dashboard_tab.winfo_children():
            w.destroy()

        tk.Label(self.dashboard_tab,text=f"Dashboard - {self.current_user}",font=("Arial",18),bg="white").pack(pady=20)

        tk.Button(self.dashboard_tab,text="Simulate Limit Exceed",
                  command=lambda:self.apply_block(30),
                  bg="#e74c3c",fg="white").pack(pady=20)

        tk.Button(self.dashboard_tab,text="Logout",
                  command=self.logout,
                  bg="#34495e",fg="white").pack(pady=10)

        self.notebook.select(3)

    def logout(self):
        self.current_user=None
        self.notebook.select(0)

root=tk.Tk()
PhoneUsageLimiter(root)
root.mainloop()
