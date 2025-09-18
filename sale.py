import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

con = sqlite3.connect("restaurant_pos.db")
c = con.cursor()
c.execute("""CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_no INTEGER,
    item TEXT,
    qty INTEGER,
    price REAL,
    total REAL,
    date TEXT,
    status TEXT
)""")
con.commit()

root = tk.Tk()
root.title("🍴 Restaurant POS System")
root.geometry("1000x650")
root.configure(bg="#1E1E2F") 

title_lbl = tk.Label(root, text="🍽️ Restaurant POS System",
                     font=("Calibri", 24, "bold"),
                     bg="#6C63FF", fg="white", pady=10)
title_lbl.pack(fill="x")

frame = tk.Frame(root, bg="#F9F9F9", bd=3, relief="ridge")
frame.pack(pady=15, padx=20, fill="x")

tk.Label(frame, text="Table No:", font=("Segoe UI", 12, "bold"), bg="#F9F9F9", fg="#333").grid(row=0, column=0, padx=5, pady=5, sticky="w")
table_var = tk.StringVar()
tk.Entry(frame, textvariable=table_var, font=("Segoe UI", 12), bg="#E6E6FA").grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame, text="Item Name:", font=("Segoe UI", 12, "bold"), bg="#F9F9F9", fg="#333").grid(row=0, column=2, padx=5, pady=5, sticky="w")
item_var = tk.StringVar()
tk.Entry(frame, textvariable=item_var, font=("Segoe UI", 12), bg="#E6E6FA").grid(row=0, column=3, padx=5, pady=5)

tk.Label(frame, text="Quantity:", font=("Segoe UI", 12, "bold"), bg="#F9F9F9", fg="#333").grid(row=1, column=0, padx=5, pady=5, sticky="w")
qty_var = tk.StringVar()
tk.Entry(frame, textvariable=qty_var, font=("Segoe UI", 12), bg="#E6E6FA").grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame, text="Price (₹):", font=("Segoe UI", 12, "bold"), bg="#F9F9F9", fg="#333").grid(row=1, column=2, padx=5, pady=5, sticky="w")
price_var = tk.StringVar()
tk.Entry(frame, textvariable=price_var, font=("Segoe UI", 12), bg="#E6E6FA").grid(row=1, column=3, padx=5, pady=5)

bill_frame = tk.Frame(root, bg="#F9F9F9", bd=3, relief="ridge")
bill_frame.pack(pady=10, padx=20, fill="both", expand=True)

style = ttk.Style()
style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), foreground="#6C63FF")
style.configure("Treeview", font=("Segoe UI", 11), rowheight=28)

cols = ("Table", "Item", "Qty", "Price", "Total")
tree = ttk.Treeview(bill_frame, columns=cols, show="headings")
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")
tree.pack(fill="both", expand=True)

def validate_inputs():
    if not table_var.get() or not item_var.get() or not qty_var.get() or not price_var.get():
        messagebox.showerror("Error", " All fields are required!")
        return False

    if not table_var.get().isdigit() or not (1 <= int(table_var.get()) <= 20):
        messagebox.showerror("Error", "Table No must be between 1-20")
        return False

    try:
        qty = int(qty_var.get())
        if qty <= 0:
            messagebox.showerror("Error", "Quantity must be greater than 0")
            return False
    except ValueError:
        messagebox.showerror("Error", "Quantity must be a valid number")
        return False

    try:
        price = float(price_var.get())
        if price <= 0:
            messagebox.showerror("Error", "Price must be greater than 0")
            return False
    except ValueError:
        messagebox.showerror("Error", "Price must be a valid number")
        return False

    return True

def add_order():
    if not validate_inputs():
        return

    table = int(table_var.get())
    item = item_var.get().strip().title()
    qty = int(qty_var.get())
    price = float(price_var.get())
    total = qty * price
    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    c.execute("INSERT INTO orders (table_no, item, qty, price, total, date, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (table, item, qty, price, total, today, "Pending"))
    con.commit()

    tree.insert("", "end", values=(table, item, qty, f"₹{price:.2f}", f"₹{total:.2f}"))

    table_var.set("")
    item_var.set("")
    qty_var.set("")
    price_var.set("")

def generate_bill():
    items = tree.get_children()
    if not items:
        messagebox.showwarning("Empty Bill", "No items added yet!")
        return

    total_amount = 0
    bill_text = "========== 🍴 Restaurant Bill 🍴 ==========\n\n"
    bill_text += f"{'Table':<8}{'Item':<20}{'Qty':<6}{'Price':<10}{'Total':<10}\n"
    bill_text += "-" * 55 + "\n"

    for item in items:
        vals = tree.item(item, "values")
        bill_text += f"{vals[0]:<8}{vals[1]:<20}{vals[2]:<6}{vals[3]:<10}{vals[4]:<10}\n"
        total_amount += float(vals[4].replace("₹", ""))

    bill_text += "-" * 55 + "\n"
    bill_text += f"{'Grand Total':<44}₹{total_amount:.2f}\n"
    bill_text += "=" * 55

    top = tk.Toplevel(root)
    top.title("Final Bill")
    top.configure(bg="#FFF8E7")
    text_widget = tk.Text(top, font=("Consolas", 12), width=60, height=25, wrap="word", bg="#FFF8E7", fg="#333")
    text_widget.pack(padx=10, pady=10)
    text_widget.insert("1.0", bill_text)
    text_widget.config(state="disabled")

def open_kitchen_screen():
    kitchen = tk.Toplevel(root)
    kitchen.title("👨‍🍳 Kitchen Orders")
    kitchen.geometry("650x400")
    kitchen.configure(bg="#FFF0F5")

    tk.Label(kitchen, text="Pending Orders for Kitchen",
             font=("Calibri", 16, "bold"), bg="#FF69B4", fg="white").pack(fill="x")

    k_cols = ("Table", "Item", "Qty", "Status")
    k_tree = ttk.Treeview(kitchen, columns=k_cols, show="headings")
    for col in k_cols:
        k_tree.heading(col, text=col)
        k_tree.column(col, anchor="center")
    k_tree.pack(fill="both", expand=True, pady=10, padx=10)

    def load_orders():
        for row in k_tree.get_children():
            k_tree.delete(row)
        c.execute("SELECT table_no, item, qty, status FROM orders WHERE status='Pending'")
        for row in c.fetchall():
            k_tree.insert("", "end", values=row)
        kitchen.after(3000, load_orders) 

    load_orders()

btn_frame = tk.Frame(root, bg="#1E1E2F")
btn_frame.pack(pady=15)

tk.Button(btn_frame, text="+ Add Order", command=add_order,
          bg="#28a745", fg="white", font=("Segoe UI", 12, "bold"), width=15).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="🧾 Generate Bill", command=generate_bill,
          bg="#dc3545", fg="white", font=("Segoe UI", 12, "bold"), width=15).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="👨‍🍳 Kitchen Screen", command=open_kitchen_screen,
          bg="#fd7e14", fg="white", font=("Segoe UI", 12, "bold"), width=15).grid(row=0, column=2, padx=10)

root.mainloop()
