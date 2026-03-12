import customtkinter as ctk
import json, os, datetime
import math

# ================= CONFIG =================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

APP_W, APP_H = 1100, 700
DATA_FILE = "task.json"

# ================= DATA =================
def default_data():
    return {
        "tasks": [],
        "notes": "",
        "calendar": {},
        "versity": {},  # subjects and notes
        "streak": 0,
        "last_study_date": ""
    }

def load_data():
    if not os.path.exists(DATA_FILE):
        return default_data()
    try:
        with open(DATA_FILE, "r") as f:
            d = json.load(f)
            if isinstance(d, dict):
                return d
    except:
        pass
    return default_data()

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

# ================= APP =================
app = ctk.CTk()
app.geometry(f"{APP_W}x{APP_H}")
app.title("NextPath")

# ================= LAYOUT =================
sidebar = ctk.CTkFrame(app, width=180, corner_radius=0)
sidebar.pack(side="left", fill="y")

main = ctk.CTkFrame(app)
main.pack(side="right", fill="both", expand=True)

# ---------------- TOP SEARCH BAR ----------------
top_bar = ctk.CTkFrame(main)
top_bar.pack(fill="x")

search_var = ctk.StringVar()
search_entry = ctk.CTkEntry(top_bar, textvariable=search_var, placeholder_text="Search tasks...")
search_entry.pack(fill="x", padx=20, pady=10)

# ---------------- CLEAR CONTENT (KEEP TOP BAR) ----------------
def clear_content():
    for w in main.winfo_children():
        if w != top_bar:
            w.destroy()

# ================= DASHBOARD =================
def dashboard():
    clear_content()
    content = ctk.CTkFrame(main)
    content.pack(fill="both", expand=True, padx=25, pady=25)

    today = str(datetime.date.today())
    tasks = data["tasks"]

    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    today_tasks = len(data["calendar"].get(today, []))

    # ---------------- Half-circle progress ----------------
    progress_value = 0 if total == 0 else done / total

    # Old half-circle code
    canvas_bg = "#1f1f1f"  # dark gray
    canvas = ctk.CTkCanvas(content, width=200, height=120, bg=canvas_bg, highlightthickness=0)
    canvas.grid(row=0, column=0, columnspan=2, pady=10)

    start = 180
    extent = progress_value * 180
    canvas.create_arc(10, 10, 190, 190, start=start, extent=extent, style="arc", width=20, outline="#2ABADF")
    canvas.create_text(100, 100, text=f"{int(progress_value*100)}%", font=("Arial", 16, "bold"), fill="white")

    # Full-circle progress replacement
    def create_circle_progress(parent, progress, size=200, thickness=20, bg_color="#1f1f1f", fg_color="#2ABADF"):
        canvas = ctk.CTkCanvas(parent, width=size, height=size, bg=bg_color, highlightthickness=0)
        canvas.grid(row=0, column=0, columnspan=2, pady=10)

        # Background circle
        canvas.create_oval(thickness, thickness, size-thickness, size-thickness, outline="#555555", width=thickness)

        # Progress arc
        canvas.create_arc(thickness, thickness, size-thickness, size-thickness,
                        start=90, extent=-progress*360, style="arc", outline=fg_color, width=thickness)

        # Percentage text
        canvas.create_text(size/2, size/2, text=f"{int(progress*100)}%", font=("Arial", 20, "bold"), fill="white")
    create_circle_progress(content, progress_value)



    # ---------------- Cards ----------------
    def card(title, value):
        frame = ctk.CTkFrame(content, corner_radius=15)
        label1 = ctk.CTkLabel(frame, text=title, font=("Arial", 14))
        label2 = ctk.CTkLabel(frame, text=value, font=("Arial", 28, "bold"))
        label1.pack(pady=(15, 0))
        label2.pack(pady=(0, 15))
        return frame

    cards = [
        card("Total Tasks", str(total)),
        card("Completed", str(done)),
        card("Today's Goals", str(today_tasks)),
        card("Current Streak", str(data.get("streak", 0)))
    ]

    for i, c in enumerate(cards):
        c.grid(row=(i//2)+1, column=i%2, padx=15, pady=15, sticky="nsew")

    content.grid_columnconfigure((0, 1), weight=1)
    content.grid_rowconfigure((1, 2), weight=1)

# ================= TASKS =================
def open_tasks():
    clear_content()
    container = ctk.CTkFrame(main)
    container.pack(fill="both", expand=True)

    entry = ctk.CTkEntry(container, placeholder_text="New task...")
    entry.pack(fill="x", padx=20, pady=10)

    list_frame = ctk.CTkScrollableFrame(container)
    list_frame.pack(fill="both", expand=True, padx=20, pady=10)

    progress = ctk.CTkLabel(container, text="")
    progress.pack(pady=5)

    def refresh(*args):
        for w in list_frame.winfo_children():
            w.destroy()
        keyword = search_var.get().lower()
        visible = [t for t in data["tasks"] if keyword in t["text"].lower()]
        done_count = sum(1 for t in visible if t["done"])

        for t in visible:
            row = ctk.CTkFrame(list_frame)
            row.pack(fill="x", pady=4)
            label = ctk.CTkLabel(row, text=t["text"])
            label.pack(side="left", padx=10)
            def toggle(task=t):
                task["done"] = not task["done"]
                save_data()
                refresh()
            def delete(task=t):
                data["tasks"].remove(task)
                save_data()
                refresh()
            ctk.CTkButton(row, text="✓", width=40, command=toggle).pack(side="right")
            ctk.CTkButton(row, text="✕", width=40, command=delete).pack(side="right")

        progress.configure(text=f"Progress: {done_count}/{len(visible)}")

    def add():
        text = entry.get().strip()
        if not text:
            return
        data["tasks"].append({"text": text, "done": False})
        entry.delete(0, "end")
        save_data()
        refresh()

    entry.bind("<Return>", lambda e: add())
    search_var.trace_add("write", refresh)
    ctk.CTkButton(container, text="Add Task", command=add).pack(pady=5)
    refresh()

# ================= NOTES =================
def open_notes():
    clear_content()
    box = ctk.CTkTextbox(main)
    box.pack(fill="both", expand=True, padx=20, pady=20)
    box.insert("1.0", data["notes"])
    def save():
        data["notes"] = box.get("1.0", "end")
        save_data()
    ctk.CTkButton(main, text="Save Notes", command=save).pack(pady=10)

# ================= CALENDAR =================
def open_calendar():
    clear_content()
    today = str(datetime.date.today())
    date_entry = ctk.CTkEntry(main)
    date_entry.insert(0, today)
    date_entry.pack(pady=10)
    task_entry = ctk.CTkEntry(main, placeholder_text="Task for day")
    task_entry.pack(fill="x", padx=20)
    box = ctk.CTkTextbox(main)
    box.pack(fill="both", expand=True, padx=20, pady=10)
    def refresh():
        box.delete("1.0", "end")
        for t in data["calendar"].get(date_entry.get(), []):
            box.insert("end", "• " + t + "\n")
    def add():
        d = date_entry.get()
        t = task_entry.get()
        if not t:
            return
        data["calendar"].setdefault(d, []).append(t)
        task_entry.delete(0, "end")
        save_data()
        refresh()
    ctk.CTkButton(main, text="Add", command=add).pack()
    date_entry.bind("<Return>", lambda e: refresh())
    refresh()

# ================= SETTINGS =================
def open_settings():
    clear_content()
    ctk.CTkLabel(main, text="Settings", font=("Arial", 22)).pack(pady=20)
    def toggle_mode():
        mode = ctk.get_appearance_mode()
        ctk.set_appearance_mode("light" if mode=="Dark" else "dark")
    ctk.CTkButton(main, text="Toggle Dark/Light", command=toggle_mode).pack(pady=20)

# ================= VERSITY / STUDY =================
def open_versity():
    clear_content()
    frame = ctk.CTkFrame(main)
    frame.pack(fill="both", expand=True, padx=20, pady=20)

    subject_entry = ctk.CTkEntry(frame, placeholder_text="Add new subject...")
    subject_entry.pack(fill="x", pady=5)

    subject_list = ctk.CTkScrollableFrame(frame, height=200)
    subject_list.pack(fill="both", expand=True, pady=10)

    notes_box = ctk.CTkTextbox(frame, height=150)
    notes_box.pack(fill="x", pady=10)

    progress_label = ctk.CTkLabel(frame, text="")
    progress_label.pack(pady=5)

    def refresh():
        for w in subject_list.winfo_children():
            w.destroy()
        subjects = data["versity"]
        for sub, info in subjects.items():
            row = ctk.CTkFrame(subject_list)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=sub).pack(side="left", padx=10)
            def select(s=sub):
                notes_box.delete("1.0", "end")
                notes_box.insert("1.0", data["versity"][s]["notes"])
            def mark_done(s=sub):
                data["versity"][s]["done"] = True
                update_streak()
                save_data()
                refresh()
            ctk.CTkButton(row, text="View Notes", width=80, command=select).pack(side="right", padx=2)
            ctk.CTkButton(row, text="Done", width=60, command=lambda s=sub: mark_done(s)).pack(side="right", padx=2)

        # Update progress
        total = len(subjects)
        done = sum(1 for info in subjects.values() if info.get("done", False))
        progress_label.configure(text=f"Daily Study Progress: {done}/{total}")

    def add_subject():
        s = subject_entry.get().strip()
        if not s:
            return
        data["versity"].setdefault(s, {"notes":"", "done":False})
        subject_entry.delete(0, "end")
        save_data()
        refresh()

    def save_notes():
        for s in data["versity"]:
            if s == subject_entry.get().strip(): 
                data["versity"][s]["notes"] = notes_box.get("1.0","end")
        save_data()
        refresh()

    def update_streak():
        today = str(datetime.date.today())
        last = data.get("last_study_date","")
        if last == str(datetime.date.today() - datetime.timedelta(days=1)):
            data["streak"] += 1
        elif last != today:
            data["streak"] = 1
        data["last_study_date"] = today

    ctk.CTkButton(frame, text="Add Subject", command=add_subject).pack(pady=5)
    ctk.CTkButton(frame, text="Save Notes", command=save_notes).pack(pady=5)

    refresh()

# ================= SIDEBAR =================
ctk.CTkLabel(sidebar, text="NextPath", font=("Arial", 22, "bold")).pack(pady=25)

def tab(name, cmd):
    ctk.CTkButton(sidebar, text=name, command=cmd).pack(fill="x", padx=10, pady=5)

tab("Dashboard", dashboard)
tab("Tasks", open_tasks)
tab("Notes", open_notes)
tab("Calendar", open_calendar)
tab("Versity", open_versity)
tab("Settings", open_settings)

dashboard()
app.mainloop()
