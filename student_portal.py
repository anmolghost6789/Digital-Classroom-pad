import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
import hashlib
import os
import random
from PIL import Image, ImageDraw, ImageTk, ImageFont
import sys
from io import StringIO

# ------------------ Global Variables ------------------
logged_user_info = {}
app_assets = {}
root = None 

# ------------------ Database Connection and Setup ------------------

def get_connection():
    """Establishes a connection to the MySQL database."""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Gupta#0520@",
            database="student_app_db"
        )
        return conn
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Failed to connect to MySQL: {err}")
        return None

def setup_database():

    
    """Creates the database and tables if they don't exist."""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Gupta#0520@"
        )
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS student_app_db")
        cursor.close()
        conn.close()

        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    college VARCHAR(255) NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id INT,
                    content LONGTEXT,
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS results (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id INT,
                    score INT,
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
    except mysql.connector.Error as err:
        messagebox.showerror("Database Setup Error", f"Failed to set up database: {err}")

def hash_password(password):
    """Hashes a password using SHA-256 for secure storage."""
    return hashlib.sha256(password.encode()).hexdigest()

# ------------------ UI Styling & Assets ------------------

def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width / 2) - (width / 2)
    y = (screen_height / 2) - (height / 2)
    window.geometry(f'{width}x{height}+{int(x)}+{int(y)}')

def create_rounded_rectangle(draw, x1, y1, x2, y2, radius, fill):
    draw.ellipse((x1, y1, x1 + radius * 2, y1 + radius * 2), fill=fill)
    draw.ellipse((x2 - radius * 2, y1, x2, y1 + radius * 2), fill=fill)
    draw.ellipse((x1, y2 - radius * 2, x1 + radius * 2, y2), fill=fill)
    draw.ellipse((x2 - radius * 2, y2 - radius * 2, x2, y2), fill=fill)
    draw.rectangle((x1 + radius, y1, x2 - radius, y2), fill=fill)
    draw.rectangle((x1, y1 + radius, x2, y2 - radius), fill=fill)

def create_icon_image(icon_path, bg_color, size=(64, 64), radius=15):
    if not root:
        return None
        
    try:
        icon_raw = Image.open(icon_path).convert("RGBA")
        icon_raw = icon_raw.resize((int(size[0] * 0.6), int(size[1] * 0.6)), Image.Resampling.LANCZOS)
        
        base_image = Image.new("RGBA", size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(base_image)
        create_rounded_rectangle(draw, 0, 0, size[0], size[1], radius, bg_color)
    
        offset = ((size[0] - icon_raw.width) // 2, (size[1] - icon_raw.height) // 2)
        base_image.paste(icon_raw, offset, icon_raw)
        
        return ImageTk.PhotoImage(base_image)
    except FileNotFoundError:
        return None

def load_app_assets():
    if not root:
        return

    icon_dir = "icons"
    os.makedirs(icon_dir, exist_ok=True)

    def create_dummy_icon(path, text, color, size=(128, 128), font_size=80):
        dummy_img = Image.new("RGB", size, color)
        draw = ImageDraw.Draw(dummy_img)
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            x = (size[0] - text_width) // 2
            y = (size[1] - text_height) // 2
            draw.text((x, y), text, font=font, fill="white")
        except Exception:
            draw.text((20, 20), text, fill="white")
        dummy_img.save(path)

    if not os.path.exists(os.path.join(icon_dir, "app_logo.png")):
        create_dummy_icon(os.path.join(icon_dir, "app_logo.png"), "🎓", "#3498db", size=(150, 150), font_size=100)
    if not os.path.exists(os.path.join(icon_dir, "notes_icon.png")):
        create_dummy_icon(os.path.join(icon_dir, "notes_icon.png"), "📝", "#92d050")
    if not os.path.exists(os.path.join(icon_dir, "tests_icon.png")):
        create_dummy_icon(os.path.join(icon_dir, "tests_icon.png"), "🧾", "#8ac8d2")
    if not os.path.exists(os.path.join(icon_dir, "coding_icon.png")):
        create_dummy_icon(os.path.join(icon_dir, "coding_icon.png"), "💻", "#020a0f")
    if not os.path.exists(os.path.join(icon_dir, "performance_icon.png")):
        create_dummy_icon(os.path.join(icon_dir, "performance_icon.png"), "📊", "#9b59b6")

    app_assets["app_logo"] = ImageTk.PhotoImage(Image.open(os.path.join(icon_dir, "app_logo.png")).resize((100, 100), Image.Resampling.LANCZOS))
    app_assets["notes"] = create_icon_image(os.path.join(icon_dir, "notes_icon.png"), "#4b99d4", size=(80, 80))
    app_assets["tests"] = create_icon_image(os.path.join(icon_dir, "tests_icon.png"), "#cf64cb", size=(80, 80))
    app_assets["coding"] = create_icon_image(os.path.join(icon_dir, "coding_icon.png"), "#6c1c59", size=(80, 80))
    app_assets["performance"] = create_icon_image(os.path.join(icon_dir, "performance_icon.png"), "#9b59b6", size=(80, 80))

# ------------------ Screen Transitions ------------------

def show_frame(frame):
    frame.tkraise()

# ------------------ Application Screens ------------------

def create_login_register_screen(parent):
    main_frame = tk.Frame(parent, bg="#F5F5F5")
    main_frame.pack(fill="both", expand=True)

    notebook = ttk.Notebook(main_frame)
    notebook.pack(expand=True, fill="both", padx=20, pady=20)

    register_frame = ttk.Frame(notebook)
    notebook.add(register_frame, text="Register")
    
    global reg_name, reg_email, reg_pass, reg_college
    tk.Label(register_frame, text="Name", font=("Helvetica", 12)).pack(pady=(10, 0))
    reg_name = ttk.Entry(register_frame, width=30)
    reg_name.pack(pady=5)
    
    tk.Label(register_frame, text="Email", font=("Helvetica", 12)).pack(pady=(5, 0))
    reg_email = ttk.Entry(register_frame, width=30)
    reg_email.pack(pady=5)
    
    tk.Label(register_frame, text="Password", font=("Helvetica", 12)).pack(pady=(5, 0))
    reg_pass = ttk.Entry(register_frame, show="*", width=30)
    reg_pass.pack(pady=5)
    
    tk.Label(register_frame, text="College", font=("Helvetica", 12)).pack(pady=(5, 0))
    reg_college = ttk.Entry(register_frame, width=30)
    reg_college.pack(pady=5)
    
    register_btn = ttk.Button(register_frame, text="Register", command=register)
    register_btn.pack(pady=20)

    login_frame = ttk.Frame(notebook)
    notebook.add(login_frame, text="Login")
    
    global log_email, log_pass
    tk.Label(login_frame, text="Email", font=("Helvetica", 12)).pack(pady=(20, 0))
    log_email = ttk.Entry(login_frame, width=30)
    log_email.pack(pady=5)
    
    tk.Label(login_frame, text="Password", font=("Helvetica", 12)).pack(pady=(10, 0))
    log_pass = ttk.Entry(login_frame, show="*", width=30)
    log_pass.pack(pady=5)
    
    login_btn = ttk.Button(login_frame, text="Login", command=lambda: login(login_frame))
    login_btn.pack(pady=20)

    return main_frame

def create_dashboard_screen(parent):
    dashboard_frame = tk.Frame(parent, bg="#27496B")  # Light blue background
    dashboard_frame.pack(fill="both", expand=True)

    # Title bar
    title_bar = tk.Frame(dashboard_frame, bg="#2c3e50", height=60)
    title_bar.pack(fill="x")
    title_label = tk.Label(title_bar, text="Digital Classroom Pad", fg="white", bg="#2c3e50",
                           font=("Helvetica", 16, "bold"))
    title_label.pack(side="left", padx=15, pady=15)

    def logout_action():
        show_frame(login_register_frame)
        messagebox.showinfo("Logout", "You have been logged out.")

    logout_button = tk.Button(title_bar, text="Logout", bg="#e74c3c", fg="white", relief="flat",
                              bd=0, font=("Helvetica", 10, "bold"), command=logout_action)
    logout_button.pack(side="right", padx=10)

    # Welcome label
    welcome_label = tk.Label(dashboard_frame, text="", font=("Helvetica", 14, "bold"), 
                             bg="#E6F0FA", fg="#333333")
    welcome_label.pack(pady=10)

    def update_welcome_label(event=None):
        if logged_user_info:
            welcome_label.config(text=f"Welcome, {logged_user_info['name']}!")

    dashboard_frame.bind("<Visibility>", update_welcome_label)

    # App icons grid
    app_grid_frame = tk.Frame(dashboard_frame, bg="#E6F0FA")
    app_grid_frame.pack(expand=True)

    # Apps list
    apps = [
        ("Notes", app_assets.get("notes"), open_notes),
        ("Tests", app_assets.get("tests"), open_test),
        ("Coding", app_assets.get("coding"), open_coding),
        ("Performance", app_assets.get("performance"), open_performance),
        ("Save Notes", app_assets.get("notes"), view_notes_dashboard),
    ]

    # Centered grid calculation
    rows = 2
    cols = 2
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            if idx >= len(apps):
                break
            text, icon, command = apps[idx]
            btn = tk.Button(app_grid_frame, image=icon, text=text, compound="top", font=("Helvetica", 12),
                            bg="#FFFFFF", fg="#333333", bd=0, relief="raised", padx=15, pady=10,
                            command=command)
            btn.grid(row=r, column=c, padx=30, pady=30)

    # Center the grid frame
    for i in range(cols):
        app_grid_frame.grid_columnconfigure(i, weight=1)

    return dashboard_frame


# ------------------ Application Logic ------------------

def register():
    global logged_user_info
    name = reg_name.get()
    email = reg_email.get()
    password = hash_password(reg_pass.get())
    college = reg_college.get()

    if not (name and email and reg_pass.get() and college):
        messagebox.showerror("Error", "All fields are required")
        return

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO students (name, email, password, college) VALUES (%s, %s, %s, %s)",
                    (name, email, password, college))
        conn.commit()

        new_student_id = cur.lastrowid
        conn.close()

        messagebox.showinfo("Success", "Registration Successful! Logging you in...")

        logged_user_info = {"id": new_student_id, "name": name, "email": email}
        show_frame(dashboard_frame)
        
    except mysql.connector.IntegrityError:
        messagebox.showerror("Error", "Email already registered")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def login(parent_frame):
    global logged_user_info
    email = log_email.get()
    password = hash_password(log_pass.get())

    if not (email and log_pass.get()):
        messagebox.showerror("Error", "All fields are required")
        return

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, email FROM students WHERE email=%s AND password=%s", (email, password))
        row = cur.fetchone()
        conn.close()
        
        if row:
            student_id, student_name, student_email = row
            logged_user_info = {"id": student_id, "name": student_name, "email": student_email}
            show_frame(dashboard_frame)
        else:
            messagebox.showerror("Error", "Invalid Credentials")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def open_notes():
    if not logged_user_info:
        messagebox.showerror("Error", "Please log in first.")
        return

    notes_win = tk.Toplevel(root)
    notes_win.title("Notes & Drawings")
    notes_win.resizable(True, True)
    center_window(notes_win, 850, 600)

    # Main tab control
    tab_control = ttk.Notebook(notes_win)
    tab_control.pack(expand=True, fill="both")

    # ------------------ Typed Notes Tab ------------------
    typed_tab = ttk.Frame(tab_control)
    tab_control.add(typed_tab, text="Typed Notes")

    tk.Label(typed_tab, text="Write your notes here:", font=("Helvetica", 14, "bold")).pack(pady=10)
    typed_text = tk.Text(typed_tab, wrap="word", font=("Helvetica", 12))
    typed_text.pack(expand=True, fill="both", padx=10, pady=5)

    color_frame = tk.Frame(typed_tab)
    color_frame.pack(pady=5)
    tk.Label(color_frame, text="Select Text Color:").pack(side="left", padx=5)
    color_var = tk.StringVar(value="black")
    colors = ["black", "red", "green", "blue", "purple", "orange"]
    color_menu = ttk.Combobox(color_frame, textvariable=color_var, values=colors, state="readonly", width=10)
    color_menu.pack(side="left", padx=5)

    def save_typed_note():
        content = typed_text.get("1.0", tk.END).strip()
        if content:
            conn = get_connection()
            if conn:
                cur = conn.cursor()
                cur.execute("INSERT INTO notes (student_id, content) VALUES (%s, %s)",
                            (logged_user_info['id'], content))
                conn.commit()
                conn.close()
                messagebox.showinfo("Saved", "Typed note saved successfully!")
    ttk.Button(typed_tab, text="Save Typed Note", command=save_typed_note).pack(pady=10)

    # ------------------ Draw Notes Tab ------------------
    draw_tab = ttk.Frame(tab_control)
    tab_control.add(draw_tab, text="Draw Notes")

    tk.Label(draw_tab, text="Draw here:", font=("Helvetica", 14, "bold")).pack(pady=5)
    canvas_frame = tk.Frame(draw_tab, bg="#e0e0e0")
    canvas_frame.pack(expand=True, fill="both", padx=10, pady=5)
    canvas = tk.Canvas(canvas_frame, bg="white", cursor="cross")
    canvas.pack(expand=True, fill="both")

    brush_color = tk.StringVar(value="black")
    brush_size = tk.IntVar(value=3)

    control_frame = tk.Frame(draw_tab)
    control_frame.pack(pady=5)

    tk.Label(control_frame, text="Color:").pack(side="left", padx=5)
    color_combo = ttk.Combobox(control_frame, textvariable=brush_color, values=colors, state="readonly", width=10)
    color_combo.pack(side="left", padx=5)

    tk.Label(control_frame, text="Brush Size:").pack(side="left", padx=5)
    size_spin = ttk.Spinbox(control_frame, from_=1, to=20, textvariable=brush_size, width=5)
    size_spin.pack(side="left", padx=5)

    def clear_canvas():
        canvas.delete("all")
    ttk.Button(control_frame, text="Clear", command=clear_canvas).pack(side="left", padx=5)

    def save_drawing():
        filename = f"draw_note_{logged_user_info['id']}_{random.randint(1000,9999)}.png"
        canvas.postscript(file="temp_note.eps")
        img = Image.open("temp_note.eps")
        img.save(filename, "PNG")
        os.remove("temp_note.eps")
        messagebox.showinfo("Saved", f"Drawing saved as {filename}")
    ttk.Button(control_frame, text="Save Drawing", command=save_drawing).pack(side="left", padx=5)

    last_x, last_y = None, None
    def start_draw(event):
        nonlocal last_x, last_y
        last_x, last_y = event.x, event.y
    def draw(event):
        nonlocal last_x, last_y
        if last_x and last_y:
            canvas.create_line(last_x, last_y, event.x, event.y, fill=brush_color.get(),
                               width=brush_size.get(), capstyle="round", smooth=True)
            last_x, last_y = event.x, event.y
    def end_draw(event):
        nonlocal last_x, last_y
        last_x, last_y = None, None
    canvas.bind("<Button-1>", start_draw)
    canvas.bind("<B1-Motion>", draw)
    canvas.bind("<ButtonRelease-1>", end_draw)

    # ------------------ Saved Notes Tab ------------------
    saved_tab = ttk.Frame(tab_control)
    tab_control.add(saved_tab, text="Saved Notes & Drawings")

    canvas_saved = tk.Canvas(saved_tab, bg="#f9f9f9")
    scrollbar = ttk.Scrollbar(saved_tab, orient="vertical", command=canvas_saved.yview)
    scroll_frame = ttk.Frame(canvas_saved)
    scroll_frame.bind("<Configure>", lambda e: canvas_saved.configure(scrollregion=canvas_saved.bbox("all")))
    canvas_saved.create_window((0,0), window=scroll_frame, anchor="nw")
    canvas_saved.configure(yscrollcommand=scrollbar.set)
    canvas_saved.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    conn = get_connection()
    if not conn: return
    cur = conn.cursor()

    # Typed notes
    cur.execute("SELECT id, content FROM notes WHERE student_id=%s", (logged_user_info['id'],))
    typed_notes = cur.fetchall()
    row_idx = 0
    for note_id, note_content in typed_notes:
        frame = tk.Frame(scroll_frame, bg="white", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        tk.Label(frame, text="Typed Note:", font=("Helvetica", 12, "bold"), bg="white").pack(anchor="w")
        text_widget = tk.Text(frame, height=4, font=("Helvetica", 11), wrap="word")
        text_widget.insert(tk.END, note_content)
        text_widget.pack(expand=True, fill="both", pady=5)

        def save_note(note_id=note_id, widget=text_widget):
            new_content = widget.get("1.0", tk.END).strip()
            cur.execute("UPDATE notes SET content=%s WHERE id=%s", (new_content, note_id))
            conn.commit()
            messagebox.showinfo("Saved", "Note updated successfully!")

        def delete_note(note_id=note_id, frame=frame):
            if messagebox.askyesno("Delete", "Are you sure you want to delete this note?"):
                cur.execute("DELETE FROM notes WHERE id=%s", (note_id,))
                conn.commit()
                frame.destroy()

        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(anchor="e", pady=5)
        ttk.Button(btn_frame, text="Save", command=save_note).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=delete_note).pack(side="left", padx=5)
        row_idx += 1

    # Drawings
    drawings = [f for f in os.listdir(".") if f.startswith(f"draw_note_{logged_user_info['id']}_") and f.endswith(".png")]
    for draw_file in drawings:
        frame = tk.Frame(scroll_frame, bg="white", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        tk.Label(frame, text="Drawing:", font=("Helvetica", 12, "bold"), bg="white").pack(anchor="w")
        img = Image.open(draw_file)
        img.thumbnail((750,400))
        img_tk = ImageTk.PhotoImage(img)
        lbl = tk.Label(frame, image=img_tk, bg="white")
        lbl.image = img_tk
        lbl.pack(anchor="center", pady=5)
        def delete_drawing(draw_file=draw_file, frame=frame):
            if messagebox.askyesno("Delete", "Are you sure you want to delete this drawing?"):
                os.remove(draw_file)
                frame.destroy()
        ttk.Button(frame, text="Delete Drawing", command=delete_drawing).pack(pady=5)
        row_idx += 1

    cur.close()
    conn.close()
def view_notes_dashboard():
    if not logged_user_info:
        messagebox.showerror("Error", "Please log in first.")
        return

    notes_win = tk.Toplevel(root)
    notes_win.title("Your Notes & Drawings")
    notes_win.resizable(True, True)
    center_window(notes_win, 850, 600)

    # Scrollable frame
    canvas = tk.Canvas(notes_win, bg="#f9f9f9")
    scrollbar = ttk.Scrollbar(notes_win, orient="vertical", command=canvas.yview)
    scroll_frame = ttk.Frame(canvas)

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    conn = get_connection()
    if not conn:
        return
    cur = conn.cursor()

    # Fetch typed notes
    cur.execute("SELECT id, content FROM notes WHERE student_id=%s", (logged_user_info['id'],))
    typed_notes = cur.fetchall()

    row_idx = 0
    for note_id, note_content in typed_notes:
        frame = tk.Frame(scroll_frame, bg="white", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")

        tk.Label(frame, text="Typed Note:", font=("Helvetica", 12, "bold"), bg="white").pack(anchor="w")
        text_widget = tk.Text(frame, height=4, font=("Helvetica", 11), wrap="word")
        text_widget.insert(tk.END, note_content)
        text_widget.pack(expand=True, fill="both", pady=5)

        def save_note(note_id=note_id, widget=text_widget):
            new_content = widget.get("1.0", tk.END).strip()
            cur.execute("UPDATE notes SET content=%s WHERE id=%s", (new_content, note_id))
            conn.commit()
            messagebox.showinfo("Saved", "Note updated successfully!")

        def delete_note(note_id=note_id, frame=frame):
            if messagebox.askyesno("Delete", "Are you sure you want to delete this note?"):
                cur.execute("DELETE FROM notes WHERE id=%s", (note_id,))
                conn.commit()
                frame.destroy()

        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(anchor="e", pady=5)
        ttk.Button(btn_frame, text="Save", command=save_note).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=delete_note).pack(side="left", padx=5)

        row_idx += 1

    # Fetch drawings
    drawings_dir = "."
    drawings = [f for f in os.listdir(drawings_dir) if f.startswith(f"draw_note_{logged_user_info['id']}_") and f.endswith(".png")]

    for draw_file in drawings:
        frame = tk.Frame(scroll_frame, bg="white", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=row_idx, column=0, padx=10, pady=5, sticky="ew")
        tk.Label(frame, text="Drawing:", font=("Helvetica", 12, "bold"), bg="white").pack(anchor="w")

        img = Image.open(draw_file)
        img.thumbnail((750, 400))
        img_tk = ImageTk.PhotoImage(img)
        lbl = tk.Label(frame, image=img_tk, bg="white")
        lbl.image = img_tk
        lbl.pack(anchor="center", pady=5)

        def delete_drawing(draw_file=draw_file, frame=frame):
            if messagebox.askyesno("Delete", "Are you sure you want to delete this drawing?"):
                os.remove(draw_file)
                frame.destroy()

        ttk.Button(frame, text="Delete Drawing", command=delete_drawing).pack(pady=5)

        row_idx += 1

    cur.close()
    conn.close()

def open_coding():
    coding = tk.Toplevel(root)
    coding.title("Coding Editor")
    center_window(coding, 700, 600)

    # Language selection
    tk.Label(coding, text="Select Language:", font=("Helvetica", 12, "bold")).pack(pady=5)
    language_var = tk.StringVar(value="Python")
    language_dropdown = ttk.Combobox(coding, textvariable=language_var, values=["Python", "C", "C++", "Java"], state="readonly")
    language_dropdown.pack(pady=5)

    # Code editor frame
    editor_frame = tk.Frame(coding)
    editor_frame.pack(expand=True, fill="both", padx=10, pady=5)

    tk.Label(editor_frame, text="Write your code:", font=("Helvetica", 14, "bold")).pack(pady=5)
    editor = tk.Text(editor_frame, bg="black", fg="lime", insertbackground="white", font=("Courier", 12))
    editor.pack(expand=True, fill="both")

    # Run button
    run_btn = ttk.Button(coding, text="Run Code")
    run_btn.pack(pady=5)

    # Output box
    tk.Label(coding, text="Output:", font=("Helvetica", 12, "bold")).pack(pady=5)
    output_text = tk.Text(coding, height=8, bg="#f0f0f0")
    output_text.pack(expand=False, fill="both", padx=10, pady=5)

    # Define run function after widgets are created
    def run_code():
        code = editor.get("1.0", tk.END)
        lang = language_var.get()
        output_text.delete("1.0", tk.END)

        if lang == "Python":
            try:
                old_stdout = sys.stdout
                sys.stdout = mystdout = StringIO()
                exec(code, {})
                sys.stdout = old_stdout
                output_text.insert(tk.END, mystdout.getvalue())
            except Exception as e:
                sys.stdout = old_stdout
                output_text.insert(tk.END, f"Error: {e}")
        else:
            ext = {"C": "c", "C++": "cpp", "Java": "java"}[lang]
            filename = f"code.{ext}"
            with open(filename, "w") as f:
                f.write(code)
            output_text.insert(tk.END, f"Code saved to {filename}. Compile/run externally.")

    run_btn.config(command=run_code)

def open_test():
    if not logged_user_info:
        messagebox.showerror("Error", "Please log in first.")
        return
    test = tk.Toplevel(root)
    test.title("Quiz/Test")
    center_window(test, 400, 300)
    tk.Label(test, text="This is where quiz questions will appear", font=("Helvetica", 14, "bold")).pack(pady=10)
    def submit_test():
        conn = get_connection()
        if conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO results (student_id, score) VALUES (%s, %s)", (logged_user_info['id'], random.randint(50, 100)))
            conn.commit()
            conn.close()
            messagebox.showinfo("Submitted", "Test submitted with score 80!")
    ttk.Button(test, text="Submit Test", command=submit_test).pack(pady=20)

def open_performance():
    if not logged_user_info:
        messagebox.showerror("Error", "Please log in first.")
        return
    perf = tk.Toplevel(root)
    perf.title("Performance")
    center_window(perf, 400, 300)
    conn = get_connection()
    if conn:
        cur = conn.cursor()
        cur.execute("SELECT score FROM results WHERE student_id=%s", (logged_user_info['id'],))
        scores = cur.fetchall()
        conn.close()
        if scores:
            avg = sum(s[0] for s in scores) / len(scores)
            tk.Label(perf, text=f"Your Average Score: {avg:.2f}", font=("Helvetica", 14, "bold")).pack(pady=10)
        else:
            tk.Label(perf, text="No performance data available", font=("Helvetica", 14, "bold")).pack(pady=10)

# ------------------ Main Application Loop ------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Digital Classroom Pad")
    center_window(root, 900, 600)

    setup_database()   # Ensures tables exist
    load_app_assets()  # Loads icons

    # ------------------ Container ------------------
    container = tk.Frame(root)
    container.grid(row=0, column=0, sticky="nsew")  # Use grid here

    # Make the container expand with window
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)

    # ------------------ Screens ------------------
    login_register_frame = create_login_register_screen(container)
    dashboard_frame = create_dashboard_screen(container)

    # Place frames in the same grid cell
    for frame in (login_register_frame, dashboard_frame):
        frame.grid(row=0, column=0, sticky="nsew")

    # Show login first
    show_frame(login_register_frame)

    root.mainloop()
