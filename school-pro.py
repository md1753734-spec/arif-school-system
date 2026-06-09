# =========================================================
# ARIF SCHOOL MANAGEMENT SYSTEM - PRO EDITION
# Added: Routine, Exam/Tabulation, and Library Modules
# Global Search Feature Enabled
# Secured with Role-Based Access Control (RBAC)
# Optimized with Professional PIL-Based Icon Pack
# =========================================================

import customtkinter as ctk
from tkinter import messagebox
import re
from datetime import datetime
from PIL import Image, ImageTk, ImageDraw
import json  # JSON ADDED
import os    # OS ADDED FOR FILE CHECKING

# =========================================================
# APP SETTINGS
# =========================================================

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# =========================================================
# MAIN APP
# =========================================================

class ArifSchoolPro(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("ARIF SCHOOL MANAGEMENT SYSTEM")
        self.geometry("1500x920")
        try:
            self.state("zoomed")  # full screen
        except Exception:
            self.attributes("-zoomed", True)

        # =========================
        # LOGIN SYSTEM DATA
        # =========================
        self.users = {
            "admin": {"password": "1234", "role": "admin"},
            "teacher": {"password": "1111", "role": "teacher"},
            "student": {"password": "2222", "role": "student"}
        }
        self.current_user = None

        # CENTRAL SCHOOL DATA STRUCTURE
        self.classes_database = {}
        self.teacher_list = []
        self.teacher_id_counter = 5001

        # GLOBAL SCHOOL LIBRARY DATA
        self.library_books = [
            {"id": "B-101", "title": "Anondo Path", "author": "Rabindranath", "status": "Available"},
            {"id": "B-102", "title": "English For Today", "author": "NCTB", "status": "Available"},
            {"id": "B-103", "title": "Basic Physics", "author": "Dr. Shahjahan Tapan", "status": "Available"}
        ]
        self.book_issues = []

        # DYNAMIC STATUS VARIABLES
        self.school_name = ""
        self.selected_class = "Class 9-10 Science"
        self.total_students = 0
        self.current_count = 0
        self.id_counter = 12001
        self.fail_threshold = 1
        self.edit_index = None

        # CLASS SUBJECTS REFERENCE
        self.class_subjects = {
            "Class 1": ["Bangla", "English", "Math"],
            "Class 2": ["Bangla", "English", "Math", "Science"],
            "Class 3": ["Bangla", "English", "Math", "Science", "Religion"],
            "Class 4": ["Bangla", "English", "Math", "Science", "Religion", "ICT"],
            "Class 5": ["Bangla", "English", "Math", "Science", "Religion", "ICT"],
            "Class 6": ["Bangla", "English", "Math", "Science", "Religion", "ICT", "BGS"],
            "Class 7": ["Bangla", "English", "Math", "Science", "Religion", "ICT", "BGS"],
            "Class 8": ["Bangla", "English", "Math", "Science", "Religion", "ICT", "BGS"],

            "Class 9-10 Science": ["Bangla", "English", "Math", "Physics", "Chemistry", "Biology", "ICT"],
            "Class 9-10 Commerce": ["Bangla", "English", "Math", "Accounting", "Finance", "Business", "ICT"],
            "Class 9-10 Arts": ["Bangla", "English", "Math", "History", "Geography", "Civics", "ICT"],

            "Class 11 Science": ["Bangla", "English", "Higher Math", "Physics", "Chemistry", "Biology", "ICT"],
            "Class 11 Commerce": ["Bangla", "English", "Accounting", "Finance", "Business Organization", "Production Management", "ICT"],
            "Class 11 Arts": ["Bangla", "English", "History", "Geography", "Civics", "Economics", "ICT"],

            "Class 12 Science": ["Bangla", "English", "Higher Math", "Physics", "Chemistry", "Biology", "ICT"],
            "Class 12 Commerce": ["Bangla", "English", "Accounting", "Finance", "Business Organization", "Production Management", "ICT"],
            "Class 12 Arts": ["Bangla", "English", "History", "Geography", "Civics", "Economics", "ICT"]
        }

        # DYNAMIC ICON GENERATION ENGINE (Falls back smoothly without asset errors)
        self.icons = {}
        self.load_icon_pack()

        # =========================================================
        # JSON DATA LOAD & SAVE SETUP (ADDED)
        # =========================================================
        self.data_file = "arif_school_data.json"
        self.load_data()  # Load data before showing login screen
        
        # When user clicks the close (X) button, run self.on_closing
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.show_login_screen()

    # =========================================================
    # JSON SAVE & LOAD FUNCTIONS (NEWLY ADDED)
    # =========================================================
    def load_data(self):
        """Loads data from the JSON file if it exists."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Update dynamic databases with loaded data
                    self.classes_database = data.get("classes_database", {})
                    self.teacher_list = data.get("teacher_list", [])
                    self.teacher_id_counter = data.get("teacher_id_counter", 5001)
                    self.library_books = data.get("library_books", self.library_books)
                    self.book_issues = data.get("book_issues", [])
                    self.school_name = data.get("school_name", "")
            except Exception as e:
                print(f"Error loading JSON data: {e}")

    def save_data(self):
        """Saves current data to the JSON file."""
        data = {
            "classes_database": self.classes_database,
            "teacher_list": self.teacher_list,
            "teacher_id_counter": self.teacher_id_counter,
            "library_books": self.library_books,
            "book_issues": self.book_issues,
            "school_name": self.school_name
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving JSON data: {e}")

    def on_closing(self):
        """Triggers when the app is closed. Saves data first, then destroys the window."""
        self.save_data()
        self.destroy()

    # =========================================================
    # DYNAMIC DOCK SYSTEM - ICON PACK ENGINE (PIL)
    # =========================================================
    def load_icon_pack(self):
        """Generates clear, vector-style high contrast flat icons on the fly using PIL."""
        shapes = {
            "login": [("oval", (4, 4, 20, 20)), ("polygon", [(6,24), (18,24), (15,14), (9,14)])],
            "load": [("polygon", [(6,6), (18,6), (12,14)]), ("line", [(12,14), (12,22)]), ("line", [(8,22), (16,22)])],
            "academic": [("polygon", [(12,4), (22,10), (12,16), (2,10)]), ("rectangle", [(6,13), (18,20)]), ("line", [(22,10), (22,20)])],
            "fee": [("oval", (5, 5, 19, 19)), ("line", [(12,3), (12,21)]), ("line", [(9,8), (15,8)]), ("line", [(9,16), (15,16)])],
            "teacher": [("oval", (8, 4, 16, 12)), ("polygon", [(4,22), (20,22), (17,14), (7,14)])],
            "routine": [("rectangle", [(4,6), (20,22)]), ("line", [(4,11), (20,11)]), ("line", [(9,6), (9,22)]), ("line", [(15,6), (15,22)])],
            "exam": [("rectangle", [(4,4), (20,22)]), ("line", [(7,9), (17,9)]), ("line", [(7,14), (17,14)]), ("line", [(7,19), (13,19)])],
            "library": [("rectangle", [(4,6), (12,22)]), ("rectangle", [(12,6), (20,22)]), ("line", [(6,10), (10,10)]), ("line", [(14,14), (18,14)])],
            "setup": [("oval", (4, 4, 20, 20)), ("oval", (9, 9, 15, 15))],
            "logout": [("rectangle", [(4,4), (14,22)]), ("polygon", [(12,9), (19,13), (12,17)])],
            "shutdown": [("oval", (5, 5, 19, 19)), ("line", [(12,2), (12,12)])],
            "proceed": [("polygon", [(6,6), (18,13), (6,20)])],
            "cancel": [("line", [(6,6), (18,18)]), ("line", [(18,6), (6,18)])],
            "save": [("rectangle", [(4,4), (20,20)]), ("rectangle", [(8,4), (16,10)])],
            "back": [("polygon", [(18,6), (6,13), (18,20)])],
            "add": [("line", [(12,5), (12,19)]), ("line", [(5,12), (19,12)])]
        }
        
        for name, primitives in shapes.items():
            img = Image.new("RGBA", (24, 24), (255, 255, 255, 0))
            draw = ImageDraw.Draw(img)
            for prim_type, coords in primitives:
                if prim_type == "oval":
                    draw.ellipse(coords, outline="#ffffff", width=2)
                elif prim_type == "polygon":
                    draw.polygon(coords, outline="#ffffff", width=2)
                elif prim_type == "rectangle":
                    draw.rectangle(coords, outline="#ffffff", width=2)
                elif prim_type == "line":
                    draw.line(coords, fill="#ffffff", width=2)
            self.icons[name] = ctk.CTkImage(light_image=img, dark_image=img, size=(20, 20))

    # =========================================================
    # HELPERS
    # =========================================================

    def get_default_class_name(self):
        return next(iter(self.class_subjects.keys()))

    def ensure_active_class_data(self):
        if not self.selected_class or self.selected_class not in self.class_subjects:
            self.selected_class = self.get_default_class_name()

        if self.selected_class not in self.classes_database:
            self.classes_database[self.selected_class] = {
                "total_slots": max(int(self.total_students or 0), 0),
                "student_list": [],
                "fee_records": {},
                "fail_threshold": 1,
                "routines": {},
                "id_counter": 12001 + (len(self.classes_database) * 1000)
            }

        class_data = self.classes_database[self.selected_class]
        self.total_students = int(class_data.get("total_slots", 0))
        self.fail_threshold = int(class_data.get("fail_threshold", 1))
        self.current_count = len(class_data.get("student_list", []))
        self.id_counter = int(class_data.get("id_counter", 12001))
        self.subjects = self.class_subjects.get(self.selected_class, [])

    def get_dynamic_class_list(self):
        dynamic_list = []
        for c_name in self.class_subjects.keys():
            if c_name in self.classes_database and len(self.classes_database[c_name]["student_list"]) > 0:
                dynamic_list.append(f"{c_name} (Saved)")
            else:
                dynamic_list.append(c_name)
        return dynamic_list

    def clean_class_name(self, selected_value):
        return selected_value.replace(" (Saved)", "").strip()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login_screen(self):
        self.clear()

        frame = ctk.CTkFrame(self, width=500, height=400, corner_radius=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        frame.pack_propagate(False)

        ctk.CTkLabel(frame, text="LOGIN SYSTEM", font=("Arial", 28, "bold")).pack(pady=20)

        self.username_entry = ctk.CTkEntry(frame, placeholder_text="Username", width=300)
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=300)
        self.password_entry.pack(pady=10)

        ctk.CTkButton(frame, text=" LOGIN", image=self.icons["login"], compound="left", command=self.check_login).pack(pady=20)

    def check_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if username in self.users and self.users[username]["password"] == password:
            self.current_user = self.users[username]
            messagebox.showinfo("Success", f"Welcome {self.current_user['role']}!")

            role = self.current_user["role"]
            self.ensure_active_class_data()

            if role == "admin":
                self.show_setup()
            elif role == "teacher":
                self.show_main_dashboard()
            elif role == "student":
                self.show_student_view()
        else:
            messagebox.showerror("Error", "Invalid Login!")

    # =========================================================
    # GLOBAL SEARCH LOGIC
    # =========================================================

    def execute_global_search(self, event=None):
        query = self.global_search_entry.get().strip().lower()
        self.search_result_box.delete("1.0", "end")

        if not query:
            return

        found = False

        for class_name, data in self.classes_database.items():
            for student in data.get("student_list", []):
                if query in str(student.get("id", "")).lower() or query in str(student.get("name", "")).lower():
                    found = True
                    result = (
                        f"[STUDENT] "
                        f"ID: {student['id']} | "
                        f"Name: {student['name']} | "
                        f"Class: {class_name} | "
                        f"Roll: {student['roll']} | "
                        f"GPA: {student.get('gpa', 'N/A')}\n"
                    )
                    self.search_result_box.insert("end", result)

        for teacher in self.teacher_list:
            if query in str(teacher.get("id", "")).lower() or query in str(teacher.get("name", "")).lower():
                found = True
                result = (
                    f"[TEACHER] "
                    f"ID: {teacher['id']} | "
                    f"Name: {teacher['name']} | "
                    f"Subject: {teacher.get('subject', 'N/A')} | "
                    f"Phone: {teacher.get('phone', 'N/A')}\n"
                )
                self.search_result_box.insert("end", result)

        if not found:
            self.search_result_box.insert("end", "❌ No matching records found...")

    # =========================================================
    # SETUP SCREEN
    # =========================================================

    def show_setup(self):
        if self.current_user and self.current_user["role"] != "admin":
            messagebox.showerror("Access Denied", "এই কনফিগারেশন প্যানেলে শুধুমাত্র অ্যাডমিনের প্রবেশাধিকার রয়েছে।")
            self.show_main_dashboard()
            return

        self.clear()
        self.ensure_active_class_data()

        frame = ctk.CTkFrame(self, width=900, height=600, corner_radius=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        frame.pack_propagate(False)

        ctk.CTkLabel(frame, text="ARIF SCHOOL MANAGEMENT SYSTEM", font=("Arial", 32, "bold")).pack(pady=(30, 16))
        ctk.CTkLabel(frame, text="School & Class Setup", font=("Arial", 22, "bold")).pack(pady=(0, 24))

        ctk.CTkLabel(frame, text="School Name", font=("Arial", 18)).pack(pady=(6, 5))
        self.school_entry = ctk.CTkEntry(frame, width=450, height=40, font=("Arial", 16))
        self.school_entry.pack(pady=(0, 14))
        if self.school_name:
            self.school_entry.insert(0, self.school_name)

        self.school_entry.bind("<Return>", lambda event: self.count_entry.focus())

        ctk.CTkLabel(frame, text="Total Students (For Selected Class)", font=("Arial", 18)).pack(pady=(6, 5))
        self.count_entry = ctk.CTkEntry(frame, width=450, height=40, font=("Arial", 16))
        self.count_entry.pack(pady=(0, 14))
        if self.total_students:
            self.count_entry.insert(0, str(self.total_students))
        self.count_entry.bind("<Return>", lambda event: self.start_system())

        ctk.CTkLabel(frame, text="Select Class to Configure/View", font=("Arial", 18)).pack(pady=(6, 5))

        current_options = self.get_dynamic_class_list()
        self.class_option = ctk.CTkOptionMenu(frame, values=current_options, width=450, height=40)
        self.class_option.pack(pady=(0, 14))

        if self.selected_class:
            has_data = self.selected_class in self.classes_database and len(self.classes_database[self.selected_class]["student_list"]) > 0
            self.class_option.set(f"{self.selected_class} (Saved)" if has_data else self.selected_class)
        else:
            self.class_option.set(self.get_default_class_name())

        ctk.CTkButton(
            frame,
            text=" LOAD / START SYSTEM",
            image=self.icons["load"],
            compound="left",
            width=320,
            height=52,
            font=("Arial", 18, "bold"),
            command=self.start_system
        ).pack(pady=28)
        self.school_entry.focus()

    def start_system(self):
        school = self.school_entry.get().strip()
        count = self.count_entry.get().strip()

        if school == "":
            messagebox.showerror("Error", "School name required")
            return

        if not count.isdigit() or int(count) <= 0:
            messagebox.showerror("Error", "Valid student count required")
            return

        self.school_name = school
        self.selected_class = self.clean_class_name(self.class_option.get())
        target_count = int(count)

        if self.selected_class not in self.classes_database:
            self.classes_database[self.selected_class] = {
                "total_slots": target_count,
                "student_list": [],
                "fee_records": {},
                "fail_threshold": 1,
                "routines": {},
                "id_counter": 12001 + (len(self.classes_database) * 1000)
            }
        else:
            self.classes_database[self.selected_class]["total_slots"] = target_count

        self.ensure_active_class_data()
        self.total_students = target_count
        
        # NOTE: self.show_main_dashboard() is called here in your original code.
        # Make sure that method exists further down in your full script!
        try:
            self.show_main_dashboard()
        except AttributeError:
            print("Dashboard method missing in snippet, but setup is saved.")
            
   # =========================================================
    # MAIN DASHBOARD
    # =========================================================

    def show_main_dashboard(self):
        self.ensure_active_class_data()
        self.clear()

        header = ctk.CTkFrame(self, height=120, corner_radius=16)
        header.pack(fill="x", padx=25, pady=(25, 10))
        header.pack_propagate(False)

        ctk.CTkLabel(header, text=self.school_name.upper() if self.school_name else "ARIF SCHOOL MANAGEMENT SYSTEM", font=("Arial", 30, "bold")).pack(pady=(15, 5))
        ctk.CTkLabel(
            header,
            text=f"Active Class Session: {self.selected_class}  |  Total Target: {self.total_students} Students",
            font=("Arial", 16, "italic", "bold"),
            text_color="#3498db"
        ).pack()

        grid_frame = ctk.CTkFrame(self, corner_radius=20)
        grid_frame.pack(fill="both", expand=True, padx=25, pady=10)

        search_container = ctk.CTkFrame(grid_frame, fg_color="transparent")
        search_container.pack(fill="x", padx=40, pady=(15, 5))

        ctk.CTkLabel(search_container, text="🔍 Global Search (Name / ID):", font=("Arial", 14, "bold"), text_color="#2ecc71").pack(side="left", padx=(0, 10))
        self.global_search_entry = ctk.CTkEntry(search_container, placeholder_text="Type Teacher/Student Name or ID to instantly search...", width=600, height=35, font=("Arial", 14))
        self.global_search_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.global_search_entry.bind("<KeyRelease>", self.execute_global_search)
        self.global_search_entry.bind("<Return>", self.execute_global_search)

        self.search_result_box = ctk.CTkTextbox(grid_frame, height=180, font=("Consolas", 13))
        self.search_result_box.pack(fill="x", padx=40, pady=(0, 10))

        ctk.CTkLabel(grid_frame, text="MAIN CENTRAL CONTROL PANEL", font=("Arial", 22, "bold")).pack(pady=(20, 10))

        switcher_frame = ctk.CTkFrame(grid_frame, fg_color="transparent")
        switcher_frame.pack(pady=(0, 15))
        ctk.CTkLabel(switcher_frame, text="Switch Active Class View:", font=("Arial", 14, "bold")).pack(side="left", padx=10)

        current_options = self.get_dynamic_class_list()
        self.dash_class_switcher = ctk.CTkOptionMenu(switcher_frame, values=current_options, width=250, command=self.switch_class_from_dashboard)
        self.dash_class_switcher.pack(side="left", padx=10)

        has_data = self.selected_class in self.classes_database and len(self.classes_database[self.selected_class]["student_list"]) > 0
        self.dash_class_switcher.set(f"{self.selected_class} (Saved)" if has_data else self.selected_class)

        buttons_container = ctk.CTkFrame(grid_frame, fg_color="transparent")
        buttons_container.pack()

        ctk.CTkButton(buttons_container, text=f"ACADEMIC & RESULTS\n({self.selected_class})", image=self.icons["academic"], compound="left", width=280, height=100, font=("Arial", 16, "bold"), corner_radius=12, command=self.enter_academic_flow).grid(row=0, column=0, padx=15, pady=15)
        ctk.CTkButton(buttons_container, text=f"FEE COLLECTION\nPORTAL ({self.selected_class})", image=self.icons["fee"], compound="left", width=280, height=100, font=("Arial", 16, "bold"), fg_color="#2c3e50", hover_color="#34495e", corner_radius=12, command=self.fee_portal_screen).grid(row=0, column=1, padx=15, pady=15)
        ctk.CTkButton(buttons_container, text="TEACHERS DIRECTORY\nDATABASE", image=self.icons["teacher"], compound="left", width=280, height=100, font=("Arial", 16, "bold"), fg_color="#27ae60", hover_color="#2ecc71", corner_radius=12, command=self.teacher_main_screen).grid(row=0, column=2, padx=15, pady=15)

        ctk.CTkButton(buttons_container, text=f"CLASS ROUTINE\nSCHEDULER (Opt 2)", image=self.icons["routine"], compound="left", width=280, height=100, font=("Arial", 16, "bold"), fg_color="#8e44ad", hover_color="#9b59b6", corner_radius=12, command=self.routine_management_screen).grid(row=1, column=0, padx=15, pady=15)
        ctk.CTkButton(buttons_container, text=f"TABULATION & EXAMS\nPORTAL (Opt 3)", image=self.icons["exam"], compound="left", width=280, height=100, font=("Arial", 16, "bold"), fg_color="#d35400", hover_color="#e67e22", corner_radius=12, command=self.tabulation_exam_screen).grid(row=1, column=1, padx=15, pady=15)
        ctk.CTkButton(buttons_container, text="SCHOOL LIBRARY\nCORE SYSTEM (Opt 4)", image=self.icons["library"], compound="left", width=280, height=100, font=("Arial", 16, "bold"), fg_color="#16a085", hover_color="#1abc9c", corner_radius=12, command=self.library_core_screen).grid(row=1, column=2, padx=15, pady=15)

        info_card = ctk.CTkFrame(grid_frame, width=900, height=100, corner_radius=12)
        info_card.pack(pady=(20, 10))
        info_card.pack_propagate(False)

        ctk.CTkLabel(info_card, text="CURRENT CLASS STATUS SUMMARY", font=("Arial", 13, "bold"), text_color="gray").pack(pady=(8, 2))
        registered_now = len(self.classes_database[self.selected_class]["student_list"])
        status_text = f"Class: {self.selected_class}   |   Allocated Slots: {self.total_students}   |   Registered Students: {registered_now}"
        ctk.CTkLabel(info_card, text=status_text, font=("Arial", 15, "bold"), text_color="#2ecc71").pack(pady=1)

        bottom_bar = ctk.CTkFrame(self, height=70, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=25, pady=(5, 20))

        ctk.CTkButton(bottom_bar, text=" ADD ANOTHER CLASS", image=self.icons["setup"], compound="left", width=250, height=40, font=("Arial", 14, "bold"), fg_color="#2980b9", hover_color="#3498db", command=self.show_setup).pack(side="left")
        ctk.CTkButton(bottom_bar, text=" LOGOUT / SWITCH USER", image=self.icons["logout"], compound="left", width=200, height=40, font=("Arial", 14, "bold"), fg_color="#d35400", hover_color="#e67e22", command=self.show_login_screen).pack(side="right", padx=10)
        ctk.CTkButton(bottom_bar, text=" SHUTDOWN SYSTEM", image=self.icons["shutdown"], compound="left", width=180, height=40, font=("Arial", 14, "bold"), fg_color="#c0392b", hover_color="#e74c3c", command=self.destroy).pack(side="right")

    def switch_class_from_dashboard(self, new_class_choice):
        cleaned_choice = self.clean_class_name(new_class_choice)
        if cleaned_choice in self.classes_database:
            self.selected_class = cleaned_choice
            self.ensure_active_class_data()
            self.show_main_dashboard()
        else:
            self.selected_class = cleaned_choice
            if self.current_user and self.current_user["role"] == "admin":
                messagebox.showinfo("Setup Required", f"{cleaned_choice} এর ডেটা পাওয়া যায়নি। সেটআপ করে নিন।")
                self.show_setup()
                self.class_option.set(new_class_choice)
            else:
                messagebox.showerror("Access Denied", f"{cleaned_choice} এর ডেটা দেখতে চান।")
                self.show_main_dashboard()

    def enter_academic_flow(self):
        self.ensure_active_class_data()
        if self.total_students <= 0:
            if self.current_user and self.current_user["role"] == "admin":
                messagebox.showinfo("Setup Needed", "Please configure the class student count first.")
                self.show_setup()
            else:
                messagebox.showerror("Notice", "অ্যাডমিন এখনও এই ক্লাসের স্টুডেন্ট সংখ্যা কনফিগার করেননি।")
            return

        if self.current_count == 0:
            self.show_policy_screen()
        else:
            self.show_academic_control_panel()

    def show_academic_control_panel(self):
        self.ensure_active_class_data()
        self.clear()

        frame = ctk.CTkFrame(self, width=700, height=500, corner_radius=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        frame.pack_propagate(False)

        current_added = len(self.classes_database[self.selected_class]["student_list"])

        ctk.CTkLabel(frame, text="ACADEMIC CONTROL CENTER", font=("Arial", 28, "bold"), text_color="#3498db").pack(pady=(40, 20))
        ctk.CTkLabel(frame, text=f"Class: {self.selected_class}", font=("Arial", 18, "bold")).pack(pady=5)
        ctk.CTkLabel(frame, text=f"Students Added: {current_added} / {self.total_students}", font=("Arial", 18)).pack(pady=(0, 30))

        ctk.CTkButton(frame, text=" ADD MORE STUDENTS", image=self.icons["add"], compound="left", width=300, height=55, font=("Arial", 18, "bold"), fg_color="#27ae60", hover_color="#2ecc71", command=self.input_screen).pack(pady=12)
        ctk.CTkButton(frame, text=" VIEW RESULT REPORT", image=self.icons["exam"], compound="left", width=300, height=55, font=("Arial", 18, "bold"), fg_color="#8e44ad", hover_color="#9b59b6", command=self.final_report).pack(pady=12)
        ctk.CTkButton(frame, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", width=300, height=55, font=("Arial", 18, "bold"), fg_color="#7f8c8d", hover_color="#95a5a6", command=self.show_main_dashboard).pack(pady=12)

    # =========================================================
    # POLICY SCREEN
    # =========================================================

    def show_policy_screen(self):
        if self.current_user and self.current_user["role"] == "student":
            messagebox.showerror("Access Denied", "শিক্ষার্থীদের জন্য এই মডিউলে প্রবেশের অনুমতি নেই।")
            self.show_student_view()
            return

        self.ensure_active_class_data()
        self.clear()

        title_frame = ctk.CTkFrame(self, corner_radius=20)
        title_frame.place(relx=0.5, rely=0.18, anchor="center")
        ctk.CTkLabel(title_frame, text=self.school_name.upper() if self.school_name else "ARIF SCHOOL MANAGEMENT SYSTEM", font=("Arial", 34, "bold")).pack(padx=20, pady=18)

        frame = ctk.CTkFrame(self, width=780, height=470, corner_radius=20)
        frame.place(relx=0.5, rely=0.58, anchor="center")
        frame.pack_propagate(False)

        ctk.CTkLabel(frame, text=f"Select Fail Policy for {self.selected_class}", font=("Arial", 26, "bold")).pack(pady=(35, 25))
        self.policy_var = ctk.IntVar(value=self.fail_threshold)

        ctk.CTkRadioButton(frame, text="১ Subject Fail = FAIL", variable=self.policy_var, value=1, font=("Arial", 18)).pack(pady=16)
        ctk.CTkRadioButton(frame, text="৩ Subject Fail = FAIL", variable=self.policy_var, value=3, font=("Arial", 18)).pack(pady=16)

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(pady=35)

        ctk.CTkButton(btn_row, text=" PROCEED TO MARKS INPUT", image=self.icons["proceed"], compound="left", width=260, height=52, font=("Arial", 16, "bold"), command=self.apply_policy_and_proceed).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text=" CANCEL", image=self.icons["cancel"], compound="left", width=140, height=52, font=("Arial", 16, "bold"), fg_color="#7f8c8d", command=self.show_main_dashboard).pack(side="left", padx=10)

    def apply_policy_and_proceed(self):
        self.fail_threshold = self.policy_var.get()
        self.ensure_active_class_data()
        self.classes_database[self.selected_class]["fail_threshold"] = self.fail_threshold
        
        # JSON SAVE TRIGGER ADDED HERE
        self.save_data()
        
        self.input_screen()

    # =========================================================
    # INPUT SCREEN
    # =========================================================

    def input_screen(self):
        if self.current_user and self.current_user["role"] == "student":
            messagebox.showerror("Access Denied", "শিক্ষার্থীদের জন্য নম্বর ইনপুট বা পরিবর্তন করার কোনো অনুমতি নেই।")
            self.show_student_view()
            return

        self.ensure_active_class_data()
        if self.total_students <= 0:
            messagebox.showinfo("Setup Needed", "Please configure total student count first.")
            self.show_setup()
            return

        self.clear()
        main = ctk.CTkScrollableFrame(self, width=1460, height=860, corner_radius=16)
        main.pack(fill="both", expand=True, padx=18, pady=18)

        header = ctk.CTkFrame(main, corner_radius=16)
        header.pack(fill="x", padx=12, pady=(12, 18))

        ctk.CTkLabel(header, text=self.school_name, font=("Arial", 28, "bold")).pack(pady=(18, 6))
        ctk.CTkLabel(header, text=f"Active Admission Portal: {self.selected_class}", font=("Arial", 20, "bold"), text_color="#3498db").pack(pady=2)
        ctk.CTkLabel(header, text=f"Student {self.current_count + 1} of {self.total_students}", font=("Arial", 16)).pack(pady=(2, 18))

        form = ctk.CTkFrame(main, corner_radius=16)
        form.pack(fill="x", padx=12, pady=12)

        top_info = ctk.CTkFrame(form, corner_radius=16)
        top_info.pack(fill="x", padx=18, pady=18)

        # ====== ADDED: LOGIC FOR EDIT DISPLAY ======
        roll_display = self.current_count + 1
        id_display = self.id_counter
        existing_student = None
        
        if getattr(self, "edit_index", None) is not None:
            existing_student = self.classes_database[self.selected_class]["student_list"][self.edit_index]
            roll_display = existing_student["roll"]
            id_display = existing_student["id"]
        # ===========================================

        ctk.CTkLabel(top_info, text=f"Roll: {roll_display}", font=("Arial", 20, "bold")).grid(row=0, column=0, padx=30, pady=18, sticky="w")
        ctk.CTkLabel(top_info, text=f"Student ID: {id_display}", font=("Arial", 20, "bold")).grid(row=0, column=1, padx=30, pady=18, sticky="w")

        ctk.CTkLabel(form, text="Student Name", font=("Arial", 18, "bold")).pack(pady=(8, 6))
        self.name_entry = ctk.CTkEntry(form, width=500, height=42, font=("Arial", 16))
        self.name_entry.pack(pady=(0, 18))

        marks_box = ctk.CTkFrame(form, corner_radius=16)
        marks_box.pack(fill="x", padx=18, pady=(0, 18))

        self.subject_entries = {}
        entries_ordered = []

        ctk.CTkLabel(marks_box, text="Enter Subject Marks", font=("Arial", 20, "bold")).pack(pady=(18, 10))

        for sub in self.subjects:
            row = ctk.CTkFrame(marks_box, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=7)
            ctk.CTkLabel(row, text=sub, font=("Arial", 16), width=260, anchor="w").pack(side="left", padx=(0, 18))
            entry = ctk.CTkEntry(row, width=220, height=38, font=("Arial", 15))
            entry.pack(side="left")
            self.subject_entries[sub] = entry
            entries_ordered.append(entry)

        # ======= ADDED: PRE-FILL DATA IF EDITING =======
        if existing_student:
            self.name_entry.insert(0, existing_student["name"])
            for sub in self.subjects:
                if sub in existing_student["marks"]:
                    self.subject_entries[sub].insert(0, str(existing_student["marks"][sub]))
        # ===============================================

        if entries_ordered:
            self.name_entry.bind("<Return>", lambda event: entries_ordered[0].focus())
            for i in range(len(entries_ordered) - 1):
                entries_ordered[i].bind("<Return>", lambda event, nex=entries_ordered[i + 1]: nex.focus())
            entries_ordered[-1].bind("<Return>", lambda event: self.save_student())

        btn_row = ctk.CTkFrame(form, fg_color="transparent")
        btn_row.pack(pady=18)

        # Changed button text slightly if editing
        btn_text = " UPDATE STUDENT" if getattr(self, "edit_index", None) is not None else " SAVE STUDENT"
        ctk.CTkButton(btn_row, text=btn_text, image=self.icons["save"], compound="left", width=220, height=48, font=("Arial", 16, "bold"), command=self.save_student).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", width=220, height=48, font=("Arial", 16, "bold"), fg_color="#7f8c8d", command=self.show_main_dashboard).pack(side="left", padx=10)
        self.name_entry.focus()

    def save_student(self):
        if self.current_user and self.current_user["role"] == "student":
            messagebox.showerror("Access Denied", "শিক্ষার্থীদের জন্য ডেটা সেভ করার অনুমতি নেই।")
            return

        self.ensure_active_class_data()
        name = self.name_entry.get().strip()
        if not re.match(r"^[A-Za-z\u0980-\u09FF\s\.\-']+$", name):
            messagebox.showerror("Error", "Invalid name")
            return

        total, gp_total, fail = 0, 0, 0
        grades, marks = [], {}

        try:
            for sub in self.subjects:
                val = self.subject_entries[sub].get().strip()
                if val == "" or not re.fullmatch(r"\d+", val):
                    raise ValueError
                mark = int(val)
                if mark < 0 or mark > 100:
                    raise ValueError

                marks[sub] = mark
                total += mark
                grade, gp = self.get_grade(mark)
                gp_total += gp
                if grade == "F":
                    fail += 1
                grades.append(f"{sub}: {mark}({grade})")

            status = "PASS" if fail < self.fail_threshold else "FAIL"
            gpa = 0.0
            if fail == 0 and len(self.subjects) > 0:
                gpa = round(gp_total / len(self.subjects), 2)

            current_class_data = self.classes_database[self.selected_class]
            
            # ====== ADDED: CHECK IF EDIT OR NEW =======
            is_edit = getattr(self, "edit_index", None) is not None
            current_roll = current_class_data["student_list"][self.edit_index]["roll"] if is_edit else self.current_count + 1
            current_id = current_class_data["student_list"][self.edit_index]["id"] if is_edit else self.id_counter
            # ==========================================

            student = {
                "roll": current_roll,
                "id": current_id,
                "class": self.selected_class,
                "name": name,
                "gpa": gpa,
                "status": status,
                "total": total,
                "percentage": round((total / (len(self.subjects) * 100)) * 100, 2) if self.subjects else 0,
                "details": " | ".join(grades),
                "marks": marks,
                "updated_at": datetime.now().strftime("%d-%m-%Y %I:%M %p")
            }

            if current_id not in current_class_data["fee_records"]:
                current_class_data["fee_records"][current_id] = {
                    "tuition": 0, "exam": 0, "others": 0, "paid": 0, "due": 0, "status": "Unpaid"
                }

            # ====== ADDED: SAVE OR UPDATE LOGIC ======
            if is_edit:
                current_class_data["student_list"][self.edit_index] = student
                self.edit_index = None  # Reset after updating
                messagebox.showinfo("Success", "Student Data Updated Successfully!")
            else:
                current_class_data["student_list"].append(student)
                self.current_count += 1
                self.id_counter += 1
                current_class_data["id_counter"] = self.id_counter
            # =========================================

            # JSON SAVE TRIGGER ADDED HERE (Saves data immediately after new student is added)
            self.save_data()

            if not is_edit and self.current_count >= self.total_students:
                self.final_report()
            elif is_edit:
                self.final_report() # Go back to report after editing
            else:
                self.input_screen()
        except ValueError:
            messagebox.showerror("Error", "Marks must be 0-100")

    def get_grade(self, m):
        if m >= 80:
            return "A+", 5.0
        elif m >= 70:
            return "A", 4.0
        elif m >= 60:
            return "A-", 3.5
        elif m >= 50:
            return "B", 3.0
        elif m >= 40:
            return "C", 2.0
        elif m >= 33:
            return "D", 1.0
        else:
            return "F", 0.0

    def get_ranked_students(self):
        self.ensure_active_class_data()
        students = self.classes_database[self.selected_class]["student_list"]

        ranked = sorted(students, key=lambda x: (x["gpa"], x["total"]), reverse=True)
        for i, s in enumerate(ranked):
            s["rank"] = i + 1
        return ranked

    def get_top_students(self, limit=5):
        ranked = self.get_ranked_students()
        return ranked[:limit]
    
    # =========================================================
    # FINAL REPORT SCREEN
    # =========================================================

    def final_report(self):
        self.ensure_active_class_data()
        self.clear()
        current_class_data = self.classes_database[self.selected_class]
        active_student_list = current_class_data["student_list"]
        active_fee_records = current_class_data["fee_records"]

        pass_count = sum(1 for s in active_student_list if s["status"] == "PASS")
        fail_count = len(active_student_list) - pass_count
        sorted_students = sorted(active_student_list, key=lambda x: x["roll"], reverse=False)

        main = ctk.CTkFrame(self, corner_radius=16)
        main.pack(fill="both", expand=True, padx=18, pady=18)

        top = ctk.CTkFrame(main, corner_radius=16)
        top.pack(fill="x", padx=16, pady=(16, 10))

        ctk.CTkLabel(top, text="ACADEMIC REPORT SHEET", font=("Arial", 28, "bold"), text_color="#2ecc71").pack(pady=(18, 6))
        ctk.CTkLabel(top, text=self.school_name, font=("Arial", 20, "bold")).pack(pady=2)
        ctk.CTkLabel(top, text=f"Class: {self.selected_class}  |  Pass: {pass_count}  |  Fail: {fail_count}", font=("Arial", 16)).pack(pady=5)

        body = ctk.CTkFrame(main, corner_radius=16)
        body.pack(fill="both", expand=True, padx=16, pady=10)

        box = ctk.CTkTextbox(body, wrap="word", font=("Consolas", 14))
        box.pack(fill="both", expand=True, padx=14, pady=14)

        text = f"SCHOOL NAME : {self.school_name}\nCLASS       : {self.selected_class}\n" + "=" * 140 + "\n"
        text += f"{'Roll':<5} | {'ID':<7} | {'Student Name':<22} | {'GPA':<5} | {'Total':<5} | {'Status':<6} | {'Fees Status':<20} | Subject Details\n" + "=" * 140 + "\n"

        for s in sorted_students:
            f_rec = active_fee_records.get(s['id'], {"status": "Unpaid", "paid": 0, "due": 0})
            f_status_string = f"{f_rec['status']} (Due:{f_rec['due']})"
            text += f"{str(s['roll']).zfill(2):<5} | {s['id']:<7} | {s['name'][:21]:<22} | {s['gpa']:<5.2f} | {s['total']:<5} | {s['status']:<6} | {f_status_string:<20} | {s['details']}\n"
            text += "-" * 140 + "\n"

        box.insert("end", text)

        bottom = ctk.CTkFrame(main, fg_color="transparent")
        bottom.pack(pady=14)
        
        back_command = self.show_student_view if self.current_user and self.current_user["role"] == "student" else self.show_main_dashboard
        ctk.CTkButton(bottom, text=" BACK", image=self.icons.get("back"), compound="left", width=160, height=44, fg_color="#2980b9", command=back_command).pack(side="left", padx=10)

        # ====== ADDED: EDIT & DELETE RECORD UI ======
        if self.current_user and self.current_user["role"] != "student":
            self.action_id_entry = ctk.CTkEntry(bottom, placeholder_text="Enter Student ID", width=160, height=44)
            self.action_id_entry.pack(side="left", padx=10)

            ctk.CTkButton(bottom, text=" EDIT", width=100, height=44, fg_color="#f39c12", hover_color="#e67e22", command=self.load_student_for_edit).pack(side="left", padx=5)
            ctk.CTkButton(bottom, text=" DELETE", width=100, height=44, fg_color="#c0392b", hover_color="#e74c3c", command=self.delete_student_record).pack(side="left", padx=5)
        # ============================================

    # ====== ADDED: FUNCTION TO LOAD DATA FOR EDIT ======
    def load_student_for_edit(self):
        target_id = self.action_id_entry.get().strip()
        if not target_id: return
        student_list = self.classes_database[self.selected_class]["student_list"]
        
        for i, s in enumerate(student_list):
            if str(s["id"]) == target_id:
                self.edit_index = i
                self.input_screen()
                return
        messagebox.showerror("Error", "Student ID Not Found!")

    # ====== ADDED: FUNCTION TO DELETE STUDENT ======
    def delete_student_record(self):
        target_id = self.action_id_entry.get().strip()
        if not target_id: return
        student_list = self.classes_database[self.selected_class]["student_list"]
        
        for i, s in enumerate(student_list):
            if str(s["id"]) == target_id:
                confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {s['name']}?")
                if confirm:
                    del student_list[i]
                    self.current_count -= 1
                    self.save_data()
                    self.final_report()
                    messagebox.showinfo("Success", "Student record deleted successfully.")
                return
        messagebox.showerror("Error", "Student ID Not Found!")
    # ===============================================

    # =========================================================
    # OPTION 2: CLASS ROUTINE MANAGEMENT SCREEN
    # =========================================================

    def routine_management_screen(self):
        if self.current_user and self.current_user["role"] == "student":
            messagebox.showerror("Access Denied", "শিক্ষার্থীদের জন্য রুটিন প্যানেলে প্রবেশের অনুমতি নেই।")
            self.show_student_view()
            return

        self.ensure_active_class_data()
        self.clear()
        main = ctk.CTkFrame(self, corner_radius=16)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main, text=f"📅 CLASS ROUTINE SCHEDULER - {self.selected_class}", font=("Arial", 24, "bold"), text_color="#9b59b6").pack(pady=15)

        form_box = ctk.CTkFrame(main, corner_radius=12)
        form_box.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(form_box, text="Day:", font=("Arial", 14, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.day_menu = ctk.CTkOptionMenu(form_box, values=["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], width=150)
        self.day_menu.grid(row=0, column=1, padx=10, pady=10)

        ctk.CTkLabel(form_box, text="Subject:", font=("Arial", 14, "bold")).grid(row=0, column=2, padx=10, pady=10, sticky="e")
        self.sub_menu = ctk.CTkOptionMenu(form_box, values=self.subjects if self.subjects else ["No Subject"], width=180)
        self.sub_menu.grid(row=0, column=3, padx=10, pady=10)

        ctk.CTkLabel(form_box, text="Time Slot:", font=("Arial", 14, "bold")).grid(row=0, column=4, padx=10, pady=10, sticky="e")
        self.time_entry = ctk.CTkEntry(form_box, placeholder_text="e.g. 09:00 AM", width=140)
        self.time_entry.grid(row=0, column=5, padx=10, pady=10)

        ctk.CTkButton(form_box, text=" Add Period", image=self.icons.get("add"), compound="left", width=120, fg_color="#27ae60", command=self.save_routine_period).grid(row=0, column=6, padx=15, pady=10)

        # ====== ADDED: DELETE ROUTINE PERIOD UI ======
        ctk.CTkLabel(form_box, text="Delete Day:", font=("Arial", 14, "bold"), text_color="#c0392b").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.del_day_menu = ctk.CTkOptionMenu(form_box, values=["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], width=150)
        self.del_day_menu.grid(row=1, column=1, padx=10, pady=10)

        ctk.CTkLabel(form_box, text="Delete Time:", font=("Arial", 14, "bold"), text_color="#c0392b").grid(row=1, column=4, padx=10, pady=10, sticky="e")
        self.del_time_entry = ctk.CTkEntry(form_box, placeholder_text="Time to delete", width=140)
        self.del_time_entry.grid(row=1, column=5, padx=10, pady=10)

        ctk.CTkButton(form_box, text=" Delete Slot", width=120, fg_color="#c0392b", hover_color="#e74c3c", command=self.delete_routine_period).grid(row=1, column=6, padx=15, pady=10)
        # =============================================

        self.routine_display = ctk.CTkTextbox(main, font=("Consolas", 14), wrap="none")
        self.routine_display.pack(fill="both", expand=True, padx=20, pady=15)
        self.refresh_routine_view()

        ctk.CTkButton(main, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", width=220, height=42, fg_color="#7f8c8d", command=self.show_main_dashboard).pack(pady=15)

    def save_routine_period(self):
        day = self.day_menu.get()
        sub = self.sub_menu.get()
        time_slot = self.time_entry.get().strip()

        if not time_slot:
            messagebox.showerror("Error", "Please provide a valid time slot!")
            return

        self.ensure_active_class_data()
        class_data = self.classes_database[self.selected_class]
        if day not in class_data["routines"]:
            class_data["routines"][day] = []

        class_data["routines"][day].append({"time": time_slot, "subject": sub})
        
        # JSON SAVE TRIGGER ADDED HERE (Saves routine changes automatically)
        self.save_data()
        
        self.time_entry.delete(0, "end")
        self.refresh_routine_view()
        messagebox.showinfo("Success", f"Period added for {day} successfully!")

    # ====== ADDED: FUNCTION TO DELETE ROUTINE ======
    def delete_routine_period(self):
        day = self.del_day_menu.get()
        time_slot = self.del_time_entry.get().strip()
        class_data = self.classes_database[self.selected_class]
        
        if day in class_data["routines"]:
            initial_len = len(class_data["routines"][day])
            class_data["routines"][day] = [p for p in class_data["routines"][day] if p["time"] != time_slot]
            
            if len(class_data["routines"][day]) < initial_len:
                self.save_data()
                self.refresh_routine_view()
                messagebox.showinfo("Deleted", "Period deleted successfully.")
                self.del_time_entry.delete(0, "end")
                return
        messagebox.showerror("Error", "Period not found!")
    # ===============================================

    def refresh_routine_view(self):
        self.ensure_active_class_data()
        self.routine_display.delete("1.0", "end")
        class_data = self.classes_database[self.selected_class]

        output = "=" * 60 + f"\n\tWEEKLY ROUTINE FOR {self.selected_class.upper()}\n" + "=" * 60 + "\n"

        if not class_data.get("routines"):
            output += "\n\t--- No routine classes scheduled yet for this term ---"
        else:
            days_order = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

            for day in days_order:
                output += f"\n📌 {day}:\n"
                if day in class_data["routines"]:
                    periods = class_data["routines"][day]
                    for p in periods:
                        output += f"  [{p['time']}] -> {p['subject']}\n"
                else:
                    output += "  --- No class ---\n"
                output += "-" * 40 + "\n"

        self.routine_display.insert("end", output)

    # =========================================================
    # OPTION 3: TABULATION SHEET & ADMIT CARDS SCREEN
    # =========================================================

    def tabulation_exam_screen(self):
        if self.current_user and self.current_user["role"] == "student":
            messagebox.showerror("Access Denied", "শিক্ষার্থীদের জন্য এই পোর্টাল অ্যাক্সেস করার অনুমতি নেই।")
            self.show_student_view()
            return

        self.ensure_active_class_data()
        self.clear()

        main = ctk.CTkFrame(self, corner_radius=16)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main, text="📊 EXAM PORTAL & TABULATION MATRIX", font=("Arial", 24, "bold"), text_color="#d35400").pack(pady=15)

        tab_control = ctk.CTkFrame(main, fg_color="transparent")
        tab_control.pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(tab_control, text=" Top 5 Students", image=self.icons["academic"], compound="left", fg_color="#27ae60", command=self.show_topper_list).pack(side="left", padx=10)
        ctk.CTkButton(tab_control, text=" Tabulation Sheet", image=self.icons["exam"], compound="left", fg_color="#d35400", command=self.generate_tabulation_grid).pack(side="left", padx=10)
        ctk.CTkButton(tab_control, text=" Admit Cards", image=self.icons["routine"], compound="left", fg_color="#2980b9", command=self.generate_admit_cards).pack(side="left", padx=10)

        ctk.CTkButton(main, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", fg_color="#7f8c8d", command=self.show_main_dashboard).pack(pady=10)

        self.exam_output_box = ctk.CTkTextbox(main, font=("Consolas", 13))
        self.exam_output_box.pack(fill="both", expand=True, padx=20, pady=15)

    def generate_tabulation_grid(self):
        self.ensure_active_class_data()
        self.exam_output_box.delete("1.0", "end")
        ranked_students = self.get_ranked_students()

        if not ranked_students:
            self.exam_output_box.insert("end", "⚠️ No student data found!")
            return

        output = "🏆 TOP PERFORMANCE TABULATION\n"
        output += "=" * 60 + "\n\n"

        for s in ranked_students:
            output += (
                f"Rank: {s.get('rank','-')} | "
                f"Roll: {s['roll']} | "
                f"Name: {s['name']} | "
                f"GPA: {s['gpa']} | "
                f"Total: {s['total']}\n"
            )

        self.exam_output_box.insert("end", output)

    def show_topper_list(self):
        self.ensure_active_class_data()
        self.exam_output_box.delete("1.0", "end")
        top_students = self.get_top_students(5)

        if not top_students:
            self.exam_output_box.insert("end", "⚠️ No student data found!")
            return

        output = "🏆 TOP 5 STUDENTS (BY GPA)\n"
        output += "=" * 50 + "\n\n"

        for i, s in enumerate(top_students, start=1):
            output += f"{i}. {s['name']}\n"
            output += f"     GPA: {s['gpa']} | Total: {s['total']} | Roll: {s['roll']}\n\n"

        self.exam_output_box.insert("end", output)

    def generate_admit_cards(self):
        self.ensure_active_class_data()
        self.exam_output_box.delete("1.0", "end")
        student_list = self.classes_database[self.selected_class]["student_list"]

        if not student_list:
            self.exam_output_box.insert("end", "⚠️ No student data found!")
            return

        output = ""
        for s in student_list:
            output += "+" + "-" * 55 + "+\n"
            output += f"|        OFFICIAL EXAM ADMIT CARD        |\n"
            output += f"|  SCHOOL : {self.school_name[:30]:<30} |\n"
            output += "+" + "-" * 55 + "+\n"
            output += f"| NAME    : {s['name']:<30} |\n"
            output += f"| ID      : {s['id']:<30} |\n"
            output += f"| CLASS   : {s['class']:<30} |\n"
            output += f"| ROLL    : {str(s['roll']).zfill(2):<30} |\n"
            output += f"| GPA     : {s['gpa']:<30} |\n"
            output += "+" + "-" * 55 + "+\n\n"

        self.exam_output_box.insert("end", output)

    # =========================================================
    # OPTION 4: SCHOOL LIBRARY MANAGEMENT SYSTEM
    # =========================================================

    def library_core_screen(self):
        if self.current_user and self.current_user["role"] == "student":
            messagebox.showerror("Access Denied", "শিক্ষার্থীদের জন্য কেন্দ্রীয় লাইব্রেরি কন্ট্রোল প্যানেলে প্রবেশের অনুমতি নেই।")
            self.show_student_view()
            return

        self.ensure_active_class_data()
        self.clear()
        main = ctk.CTkFrame(self, corner_radius=16)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main, text="📚 CENTRAL SCHOOL LIBRARY GATEWAY", font=("Arial", 24, "bold"), text_color="#1abc9c").pack(pady=15)

        panels = ctk.CTkFrame(main, fg_color="transparent")
        panels.pack(fill="both", expand=True, padx=10)

        left = ctk.CTkFrame(panels, width=420, corner_radius=12)
        left.pack(side="left", fill="both", padx=10, pady=10)
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="Issue / Borrow Book", font=("Arial", 16, "bold"), text_color="#1abc9c").pack(pady=10)
        ctk.CTkLabel(left, text="Select Book:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(10,2))
        book_options = [f"{b['id']} - {b['title']}" for b in self.library_books if b["status"] == "Available"]
        self.lib_book_dropdown = ctk.CTkOptionMenu(left, values=book_options if book_options else ["No Available Books"], width=300)
        self.lib_book_dropdown.pack()

        ctk.CTkLabel(left, text="Borrower Student ID:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(10,2))
        self.borrower_id_entry = ctk.CTkEntry(left, placeholder_text="e.g. 12001", width=300)
        self.borrower_id_entry.pack()

        ctk.CTkButton(left, text=" CONFIRM TRANSACTION", image=self.icons.get("save"), compound="left", fg_color="#16a085", command=self.issue_library_book).pack(pady=(15, 30))

        # ====== ADDED: RETURN (DELETE ISSUE) BOOK UI ======
        ctk.CTkLabel(left, text="Return Book", font=("Arial", 16, "bold"), text_color="#e74c3c").pack(pady=(15, 10))
        self.return_book_id_entry = ctk.CTkEntry(left, placeholder_text="Enter Book ID to Return", width=300)
        self.return_book_id_entry.pack()
        ctk.CTkButton(left, text=" RETURN BOOK", fg_color="#c0392b", hover_color="#e74c3c", command=self.return_library_book).pack(pady=15)
        # ==================================================

        right = ctk.CTkFrame(panels, corner_radius=12)
        right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.library_textbox = ctk.CTkTextbox(right, font=("Consolas", 13))
        self.library_textbox.pack(fill="both", expand=True, padx=12, pady=12)

        self.refresh_library_ledger()
        ctk.CTkButton(main, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", width=220, height=42, fg_color="#7f8c8d", command=self.show_main_dashboard).pack(pady=15)

    def issue_library_book(self):
        selected_b_str = self.lib_book_dropdown.get()
        student_id = self.borrower_id_entry.get().strip()

        if "No Available" in selected_b_str or not student_id:
            messagebox.showerror("Error", "Invalid Book Selection or Student ID input")
            return

        book_id = selected_b_str.split(" - ")[0]

        for b in self.library_books:
            if b["id"] == book_id:
                b["status"] = "Issued"
                break

        self.book_issues.append({
            "book_id": book_id,
            "student_id": student_id,
            "date": datetime.now().strftime("%d-%m-%Y")
        })

        # JSON SAVE TRIGGER ADDED HERE (Saves library data immediately upon transaction)
        self.save_data()

        self.borrower_id_entry.delete(0, "end")
        self.refresh_library_ledger()

        new_opts = [f"{b['id']} - {b['title']}" for b in self.library_books if b["status"] == "Available"]
        self.lib_book_dropdown.configure(values=new_opts if new_opts else ["No Available Books"])
        self.lib_book_dropdown.set(new_opts[0] if new_opts else "No Available Books")

        messagebox.showinfo("Success", "Book Issued successfully in ledger database!")

    # ====== ADDED: FUNCTION TO RETURN (DELETE) BOOK ISSUE ======
    def return_library_book(self):
        book_id = self.return_book_id_entry.get().strip()
        if not book_id: return
        
        found = False
        for i, issue in enumerate(self.book_issues):
            if issue["book_id"] == book_id:
                del self.book_issues[i]
                found = True
                break
                
        if found:
            for b in self.library_books:
                if b["id"] == book_id:
                    b["status"] = "Available"
                    break
            self.save_data()
            self.refresh_library_ledger()
            
            new_opts = [f"{b['id']} - {b['title']}" for b in self.library_books if b["status"] == "Available"]
            self.lib_book_dropdown.configure(values=new_opts if new_opts else ["No Available Books"])
            self.lib_book_dropdown.set(new_opts[0] if new_opts else "No Available Books")
            self.return_book_id_entry.delete(0, "end")
            messagebox.showinfo("Success", "Book returned successfully!")
        else:
            messagebox.showerror("Error", "Book ID not found in borrowed logs.")
    # ==========================================================

    def refresh_library_ledger(self):
        self.library_textbox.delete("1.0", "end")

        log = "=" * 60 + "\n\tCURRENT BOOK DATABASE & SHELF STOCK\n" + "=" * 60 + "\n"
        for b in self.library_books:
            log += f"ID: {b['id']} | Title: {b['title']:<18} | Status: {b['status']}\n"

        log += "\n" + "=" * 60 + "\n\tACTIVE BORROWED LOGS\n" + "=" * 60 + "\n"
        if not self.book_issues:
            log += "\t--- No books are currently checked out by students ---"
        else:
            for issue in self.book_issues:
                log += f"Book: {issue['book_id']} -> Borrowed By Student ID: {issue['student_id']} on {issue['date']}\n"

        self.library_textbox.insert("end", log)
        
   # =========================================================
# FEE PORTAL LOGIC & TEACHER METHODS
# =========================================================

    def fee_portal_screen(self):
        if self.current_user and self.current_user["role"] != "admin":
            messagebox.showerror("Access Denied", "আর্থিক লেনদেন বা ফি পোর্টালে শুধুমাত্র অ্যাডমিনের প্রবেশাধিকার রয়েছে।")
            self.show_main_dashboard()
            return

        self.ensure_active_class_data()
        self.clear()
        frame = ctk.CTkFrame(self, width=950, height=760, corner_radius=20)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        frame.pack_propagate(False)

        ctk.CTkLabel(frame, text=f"FEE PORTAL - {self.selected_class}", font=("Arial", 28, "bold"), text_color="#f1c40f").pack(pady=20)

        current_class_data = self.classes_database[self.selected_class]
        active_student_list = current_class_data["student_list"]

        if not active_student_list:
            ctk.CTkLabel(frame, text="⚠️ No Student Data Found! Register students first.", font=("Arial", 16), text_color="#e74c3c").pack(pady=40)
            ctk.CTkButton(frame, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", width=220, height=45, command=self.show_main_dashboard).pack()
            return

        select_frame = ctk.CTkFrame(frame, fg_color="transparent")
        select_frame.pack(pady=10)

        roll_options = [f"Roll: {str(s['roll']).zfill(2)} - {s['name']} (ID: {s['id']})" for s in active_student_list]
        self.roll_dropdown = ctk.CTkOptionMenu(select_frame, values=roll_options, width=420, height=40, command=self.on_fee_student_selected)
        self.roll_dropdown.pack(side="left", padx=10)

        self.fee_content_box = ctk.CTkFrame(frame, fg_color="transparent")
        self.fee_content_box.pack(fill="both", expand=True, padx=40)
        self.on_fee_student_selected(roll_options[0])

    def on_fee_student_selected(self, selected_string):
        if not hasattr(self, "fee_content_box"):
            return

        for widget in self.fee_content_box.winfo_children():
            widget.destroy()

        try:
            current_class_data = self.classes_database[self.selected_class]
            extracted_roll = int(selected_string.split("-")[0].replace("Roll:", "").strip())
            target_student = next(s for s in current_class_data["student_list"] if s["roll"] == extracted_roll)
        except Exception:
            return

        self.selected_fee_student_id = target_student["id"]
        record = current_class_data["fee_records"].get(target_student["id"], {"tuition": 0, "exam": 0, "others": 0, "paid": 0, "due": 0, "status": "Unpaid"})

        fields_grid = ctk.CTkFrame(self.fee_content_box, fg_color="transparent")
        fields_grid.pack(fill="x", pady=10)

        left_col = ctk.CTkFrame(fields_grid, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=10)
        right_col = ctk.CTkFrame(fields_grid, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True, padx=10)

        ctk.CTkLabel(left_col, text="Tuition Fee (মাসিক বেতন)", font=("Arial", 12, "bold")).pack(anchor="w")
        self.tuition_entry = ctk.CTkEntry(left_col, width=350)
        self.tuition_entry.pack(pady=5)
        self.tuition_entry.insert(0, str(record["tuition"]))

        ctk.CTkLabel(left_col, text="Exam Fee (পরীক্ষা ফি)", font=("Arial", 12, "bold")).pack(anchor="w")
        self.exam_entry = ctk.CTkEntry(left_col, width=350)
        self.exam_entry.pack(pady=5)
        self.exam_entry.insert(0, str(record["exam"]))

        ctk.CTkLabel(left_col, text="Other Fees (অন্যান্য খরচ)", font=("Arial", 12, "bold")).pack(anchor="w")
        self.others_entry = ctk.CTkEntry(left_col, width=350)
        self.others_entry.pack(pady=5)
        self.others_entry.insert(0, str(record["others"]))

        ctk.CTkLabel(right_col, text="Paid Amount (পরিশোধিত টাকা)", font=("Arial", 12, "bold")).pack(anchor="w")
        self.paid_entry = ctk.CTkEntry(right_col, width=350)
        self.paid_entry.pack(pady=5)
        self.paid_entry.insert(0, str(record["paid"]))

        self.tuition_entry.bind("<KeyRelease>", self.update_fee_live)
        self.exam_entry.bind("<KeyRelease>", self.update_fee_live)
        self.others_entry.bind("<KeyRelease>", self.update_fee_live)
        self.paid_entry.bind("<KeyRelease>", self.update_fee_live)

        ctk.CTkLabel(right_col, text="Payment Status (স্ট্যাটাস)", font=("Arial", 12, "bold")).pack(anchor="w")
        self.fee_status_option = ctk.CTkOptionMenu(right_col, values=["Unpaid", "Paid", "Partial"], width=350)
        self.fee_status_option.pack(pady=5)

        ctk.CTkLabel(right_col, text="Due Amount (বাকি টাকা)", font=("Arial", 12, "bold")).pack(anchor="w")
        self.due_label = ctk.CTkLabel(right_col, text="0 TK", font=("Arial", 20, "bold"), text_color="#e74c3c")
        self.due_label.pack(pady=10)

        self.fee_status_option.set(record["status"])
        self.update_fee_live()

        ctk.CTkButton(self.fee_content_box, text=" SAVE TRANSACTION", image=self.icons["save"], compound="left", width=200, command=self.save_fee_record).pack(pady=20)
        ctk.CTkButton(self.fee_content_box, text=" BACK TO DASHBOARD", image=self.icons["back"], compound="left", fg_color="#7f8c8d", width=200, command=self.show_main_dashboard).pack()

    def update_fee_live(self, event=None):
        try:
            tuition = int(self.tuition_entry.get() or 0)
            exam = int(self.exam_entry.get() or 0)
            others = int(self.others_entry.get() or 0)
            paid = int(self.paid_entry.get() or 0)

            total = tuition + exam + others
            due = max(0, total - paid)
            self.due_label.configure(text=f"{due} TK")

            if paid == 0:
                status = "Unpaid"
            elif paid >= total:
                status = "Paid"
            else:
                status = "Partial"

            self.fee_status_option.set(status)
        except Exception:
            if hasattr(self, "due_label"):
                self.due_label.configure(text="0 TK")

    def save_fee_record(self):
        try:
            t = int(self.tuition_entry.get() or 0)
            e = int(self.exam_entry.get() or 0)
            o = int(self.others_entry.get() or 0)
            p = int(self.paid_entry.get() or 0)
            total = t + e + o
            due = total - p
            status = "Paid" if p >= total else ("Unpaid" if p == 0 else "Partial")

            self.classes_database[self.selected_class]["fee_records"][self.selected_fee_student_id] = {
                "tuition": t, "exam": e, "others": o, "paid": p, "due": max(0, due), "status": status
            }
            
            # === JSON SAVE LOGIC FOR DATABASE ===
            import json
            try:
                with open("database.json", "w", encoding="utf-8") as f:
                    json.dump(self.classes_database, f, indent=4, ensure_ascii=False)
            except Exception as ex:
                print(f"Error saving database to JSON: {ex}")
            # ====================================

            messagebox.showinfo("Success", "Finance data updated!")
            self.show_main_dashboard()
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric inputs")

    def teacher_main_screen(self):
        if self.current_user and self.current_user["role"] != "admin":
            messagebox.showerror("Access Denied", "শিক্ষক ডিরেক্টরি ম্যানেজমেন্ট সিস্টেমে শুধুমাত্র অ্যাডমিনের প্রবেশাধিকার রয়েছে।")
            self.show_main_dashboard()
            return

        self.clear()
        main = ctk.CTkScrollableFrame(self, width=1460, height=860, corner_radius=16)
        main.pack(fill="both", expand=True, padx=18, pady=18)

        body = ctk.CTkFrame(main, corner_radius=16)
        body.pack(fill="both", expand=True, padx=16, pady=10)

        left = ctk.CTkFrame(body, width=420, height=650, corner_radius=12) # Height slightly increased for edit/delete UI
        left.pack(side="left", fill="both", padx=10, pady=10)
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="Register Teacher", font=("Arial", 16, "bold")).pack(pady=10)
        self.t_name_entry = ctk.CTkEntry(left, placeholder_text="Name", width=350)
        self.t_name_entry.pack(pady=5)

        self.t_sub_entry = ctk.CTkEntry(left, placeholder_text="Subject", width=350)
        self.t_sub_entry.pack(pady=5)

        self.t_phone_entry = ctk.CTkEntry(left, placeholder_text="Phone", width=350)
        self.t_phone_entry.pack(pady=5)

        ctk.CTkButton(left, text=" REGISTER", image=self.icons.get("add", None), compound="left", command=self.add_teacher_record).pack(pady=20)

        # --- NEW: Added Edit and Delete UI elements ---
        ctk.CTkLabel(left, text="Edit / Delete Teacher", font=("Arial", 16, "bold")).pack(pady=(20, 10))
        self.t_id_entry = ctk.CTkEntry(left, placeholder_text="Enter Teacher ID (For Edit/Delete)", width=350)
        self.t_id_entry.pack(pady=5)

        btn_frame = ctk.CTkFrame(left, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text=" UPDATE", command=self.edit_teacher_record, width=165).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text=" DELETE", fg_color="#e74c3c", hover_color="#c0392b", command=self.delete_teacher_record, width=165).pack(side="left", padx=5)
        # ----------------------------------------------

        right = ctk.CTkFrame(body, height=450, corner_radius=12)
        right.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        self.teacher_textbox = ctk.CTkTextbox(right, font=("Consolas", 14))
        self.teacher_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh_teacher_list_view()

        ctk.CTkButton(main, text=" BACK TO DASHBOARD", image=self.icons.get("back", None), compound="left", width=220, command=self.show_main_dashboard).pack(pady=10)

    def show_student_view(self):
        self.clear()

        frame = ctk.CTkFrame(self, corner_radius=20)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="STUDENT DASHBOARD", font=("Arial", 30, "bold")).pack(pady=(20, 10))
        
        # FIXED: Global search frame added inside student panel layout
        search_container = ctk.CTkFrame(frame, fg_color="transparent")
        search_container.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(search_container, text="🔍 Global Search (Name / ID):", font=("Arial", 14, "bold"), text_color="#2ecc71").pack(side="left", padx=(0, 10))
        self.global_search_entry = ctk.CTkEntry(search_container, placeholder_text="Type Teacher/Student Name or ID to instantly search...", width=600, height=35, font=("Arial", 14))
        self.global_search_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.global_search_entry.bind("<KeyRelease>", self.execute_global_search)

        self.search_result_box = ctk.CTkTextbox(frame, height=150, font=("Consolas", 13))
        self.search_result_box.pack(fill="x", padx=40, pady=(0, 20))

        ctk.CTkLabel(frame, text="Only result view access allowed", font=("Arial", 18)).pack(pady=10)
        ctk.CTkButton(frame, text=" VIEW RESULT", image=self.icons.get("exam", None), compound="left", command=self.final_report).pack(pady=10)
        ctk.CTkButton(frame, text=" LOGOUT", image=self.icons.get("logout", None), compound="left", command=self.show_login_screen).pack(pady=10)

    # --- NEW: Helper method to save teacher data ---
    def save_teachers_data(self):
        import json
        try:
            teacher_data = {
                "teacher_list": self.teacher_list,
                "teacher_id_counter": self.teacher_id_counter
            }
            with open("teachers.json", "w", encoding="utf-8") as f:
                json.dump(teacher_data, f, indent=4, ensure_ascii=False)
        except Exception as ex:
            print(f"Error saving teachers to JSON: {ex}")
    # -----------------------------------------------

    def add_teacher_record(self):
        name = self.t_name_entry.get().strip()
        subject = self.t_sub_entry.get().strip()
        phone = self.t_phone_entry.get().strip()

        if not name or not subject or not phone:
            messagebox.showerror("Error", "All fields required")
            return

        teacher = {
            "id": self.teacher_id_counter,
            "name": name,
            "subject": subject,
            "phone": phone
        }

        self.teacher_list.append(teacher)
        self.teacher_id_counter += 1

        self.save_teachers_data()

        messagebox.showinfo("Success", "Teacher added successfully")
        self.refresh_teacher_list_view()
        
        # Clear fields after register
        self.t_name_entry.delete(0, 'end')
        self.t_sub_entry.delete(0, 'end')
        self.t_phone_entry.delete(0, 'end')

    # --- NEW: Teacher Edit logic added ---
    def edit_teacher_record(self):
        try:
            target_id = int(self.t_id_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid Teacher ID")
            return

        name = self.t_name_entry.get().strip()
        subject = self.t_sub_entry.get().strip()
        phone = self.t_phone_entry.get().strip()

        if not name or not subject or not phone:
            messagebox.showerror("Error", "All fields (Name, Subject, Phone) are required for update")
            return

        for t in self.teacher_list:
            if t["id"] == target_id:
                t["name"] = name
                t["subject"] = subject
                t["phone"] = phone
                self.save_teachers_data()
                self.refresh_teacher_list_view()
                messagebox.showinfo("Success", "Teacher updated successfully")
                return
        
        messagebox.showerror("Error", "Teacher ID not found")
    # -------------------------------------

    # --- NEW: Teacher Delete logic added ---
    def delete_teacher_record(self):
        try:
            target_id = int(self.t_id_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid Teacher ID")
            return

        for i, t in enumerate(self.teacher_list):
            if t["id"] == target_id:
                del self.teacher_list[i]
                self.save_teachers_data()
                self.refresh_teacher_list_view()
                messagebox.showinfo("Success", "Teacher deleted successfully")
                self.t_id_entry.delete(0, 'end')
                return

        messagebox.showerror("Error", "Teacher ID not found")
    # ---------------------------------------

    def refresh_teacher_list_view(self):
        self.teacher_textbox.delete("1.0", "end")

        text = "=== Global Teacher Directory Stash ===\n\n"
        if not self.teacher_list:
            text += "No teachers registered yet."
        else:
            for t in self.teacher_list:
                text += f"ID: {t['id']} | {t['name']} | {t['subject']} | {t['phone']}\n"

        self.teacher_textbox.insert("end", text)

# =========================================================
# RUN APP
# =========================================================
if __name__ == "__main__":
    app = ArifSchoolPro()
    app.show_login_screen()
    app.mainloop()
