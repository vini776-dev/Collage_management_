import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import pandas as pd  # Excel ke liye

# --- DATABASE LOGIC ---
def connection():
    conn = sqlite3.connect("college_admin.db")
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS students 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       name TEXT, roll TEXT, branch TEXT)""")
    conn.commit()
    return conn

# --- FUNCTIONS ---
def add_data():
    if ent_name.get()=="" or ent_roll.get()=="" or ent_branch.get()=="":
        messagebox.showwarning("Input Error", "Saari fields bharna zaroori hai!")
        return
    
    conn = connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO students (name, roll, branch) VALUES (?, ?, ?)",
                   (ent_name.get(), ent_roll.get(), ent_branch.get()))
    conn.commit()
    conn.close()
    fetch_data()
    clear_fields()
    messagebox.showinfo("Success", "Student add ho gaya!")

def fetch_data():
    conn = connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    update_table(rows)
    conn.close()

def search_data():
    search_by = search_var.get()
    search_txt = ent_search.get()
    if search_txt == "":
        fetch_data()
        return
    conn = connection()
    cursor = conn.cursor()
    query = f"SELECT * FROM students WHERE {search_by} LIKE '%{search_txt}%'"
    cursor.execute(query)
    rows = cursor.fetchall()
    update_table(rows)
    conn.close()

def update_table(rows):
    student_table.delete(*student_table.get_children())
    for row in rows:
        student_table.insert('', tk.END, values=row)

def delete_data():
    selected_item = student_table.selection()
    if not selected_item:
        messagebox.showwarning("Selection Error", "Delete karne ke liye line select karein!")
        return
    uid = student_table.item(selected_item)['values'][0]
    conn = connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=?", (uid,))
    conn.commit()
    conn.close()
    fetch_data()

def export_to_excel():
    try:
        conn = connection()
        df = pd.read_sql_query("SELECT * FROM students", conn)
        df.to_excel("student_records.xlsx", index=False)
        conn.close()
        messagebox.showinfo("Success", "Data 'student_records.xlsx' mein export ho gaya hai!")
    except Exception as e:
        messagebox.showerror("Error", f"Excel export fail: {str(e)}")

def clear_fields():
    ent_name.delete(0, tk.END)
    ent_roll.delete(0, tk.END)
    ent_branch.delete(0, tk.END)
    ent_search.delete(0, tk.END)
    fetch_data()

# --- UI DESIGN ---
root = tk.Tk()
root.title("College Management System Pro + Excel")
root.geometry("1100x650")
root.configure(bg="#f0f2f5")

title = tk.Label(root, text="COLLEGE STUDENT MANAGEMENT SYSTEM", font=("Arial", 20, "bold"), bg="#1a73e8", fg="white", pady=10)
title.pack(side=tk.TOP, fill=tk.X)

# Search Frame
search_frame = tk.Frame(root, bg="white", bd=1, relief=tk.RIDGE, pady=10)
search_frame.place(x=20, y=70, width=1060, height=60)

tk.Label(search_frame, text="Search By:", bg="white", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10)
search_var = tk.StringVar()
search_combo = ttk.Combobox(search_frame, textvariable=search_var, width=15, state="readonly")
search_combo['values'] = ("name", "roll")
search_combo.current(0)
search_combo.grid(row=0, column=1, padx=5)

ent_search = tk.Entry(search_frame, width=30, font=("Arial", 10))
ent_search.grid(row=0, column=2, padx=10)

tk.Button(search_frame, text="Search", bg="#1a73e8", fg="white", width=12, command=search_data).grid(row=0, column=3, padx=5)
tk.Button(search_frame, text="Show All", bg="#5f6368", fg="white", width=12, command=clear_fields).grid(row=0, column=4, padx=5)
tk.Button(search_frame, text="Export to Excel", bg="#217346", fg="white", width=15, command=export_to_excel).grid(row=0, column=5, padx=20)

# Input Frame
form_frame = tk.Frame(root, bg="white", bd=2, relief=tk.RIDGE, padx=20, pady=20)
form_frame.place(x=20, y=140, width=300, height=480)

tk.Label(form_frame, text="Student Details", font=("Arial", 14, "bold"), bg="white", fg="#1a73e8").pack(pady=10)

tk.Label(form_frame, text="Name", bg="white").pack(anchor="w", pady=(10,0))
ent_name = tk.Entry(form_frame, font=("Arial", 11), bd=2); ent_name.pack(fill="x")

tk.Label(form_frame, text="Roll No", bg="white").pack(anchor="w", pady=(10,0))
ent_roll = tk.Entry(form_frame, font=("Arial", 11), bd=2); ent_roll.pack(fill="x")

tk.Label(form_frame, text="Branch", bg="white").pack(anchor="w", pady=(10,0))
ent_branch = tk.Entry(form_frame, font=("Arial", 11), bd=2); ent_branch.pack(fill="x")

tk.Button(form_frame, text="Add Record", bg="#28a745", fg="white", font=("Arial", 10, "bold"), command=add_data).pack(fill="x", pady=20)
tk.Button(form_frame, text="Delete Selected", bg="#dc3545", fg="white", font=("Arial", 10, "bold"), command=delete_data).pack(fill="x")

# Table Frame
table_frame = tk.Frame(root, bd=2, relief=tk.RIDGE, bg="white")
table_frame.place(x=340, y=140, width=740, height=480)

scroll_y = tk.Scrollbar(table_frame, orient=tk.VERTICAL)
columns = ("ID", "Name", "Roll No", "Branch")
student_table = ttk.Treeview(table_frame, columns=columns, show="headings", yscrollcommand=scroll_y.set)
scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
scroll_y.config(command=student_table.yview)

for col in columns:
    student_table.heading(col, text=col)
    student_table.column(col, width=150)

student_table.pack(fill="both", expand=True)

fetch_data()
root.mainloop()