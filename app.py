"""
Personal Expense Tracker
BCA mini-project using Python, Tkinter, SQLite and Matplotlib.
Run: python app.py
"""

import sqlite3
from datetime import date, datetime
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "expenses.db"
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education",
              "Entertainment", "Health", "Other"]


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("1000x650")
        self.root.minsize(850, 560)
        self.selected_id = None
        self.conn = sqlite3.connect(DB_NAME)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)
        self.conn.commit()
        self.build_ui()
        self.load_expenses()

    def build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        header = ttk.Frame(self.root, padding=(16, 12))
        header.pack(fill="x")
        ttk.Label(header, text="Personal Expense Tracker",
                  font=("Arial", 20, "bold")).pack(anchor="w")
        ttk.Label(header, text="Record • Organize • Understand your spending",
                  font=("Arial", 10)).pack(anchor="w", pady=(3, 0))

        form = ttk.LabelFrame(self.root, text="Expense details", padding=12)
        form.pack(fill="x", padx=16, pady=6)

        self.title_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.notes_var = tk.StringVar()

        ttk.Label(form, text="Description").grid(row=0, column=0, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.title_var, width=24).grid(row=1, column=0, padx=5, pady=5)
        ttk.Label(form, text="Amount (₹)").grid(row=0, column=1, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.amount_var, width=14).grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(form, text="Category").grid(row=0, column=2, sticky="w", padx=5)
        ttk.Combobox(form, textvariable=self.category_var, values=CATEGORIES,
                     state="readonly", width=18).grid(row=1, column=2, padx=5, pady=5)
        ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=0, column=3, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.date_var, width=16).grid(row=1, column=3, padx=5, pady=5)
        ttk.Label(form, text="Notes").grid(row=0, column=4, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.notes_var, width=20).grid(row=1, column=4, padx=5, pady=5)

        actions = ttk.Frame(form)
        actions.grid(row=2, column=0, columnspan=5, sticky="w", pady=(8, 0))
        ttk.Button(actions, text="Add Expense", command=self.add_expense).pack(side="left", padx=4)
        ttk.Button(actions, text="Update Selected", command=self.update_expense).pack(side="left", padx=4)
        ttk.Button(actions, text="Delete Selected", command=self.delete_expense).pack(side="left", padx=4)
        ttk.Button(actions, text="Clear Form", command=self.clear_form).pack(side="left", padx=4)

        toolbar = ttk.Frame(self.root, padding=(16, 8))
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="Search").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=24)
        search_entry.pack(side="left", padx=6)
        search_entry.bind("<KeyRelease>", lambda _event: self.load_expenses())
        ttk.Label(toolbar, text="Category").pack(side="left", padx=(12, 0))
        self.filter_var = tk.StringVar(value="All")
        filter_box = ttk.Combobox(toolbar, textvariable=self.filter_var,
                                  values=["All"] + CATEGORIES, state="readonly", width=16)
        filter_box.pack(side="left", padx=6)
        filter_box.bind("<<ComboboxSelected>>", lambda _event: self.load_expenses())
        ttk.Button(toolbar, text="Refresh", command=self.load_expenses).pack(side="left", padx=5)
        ttk.Button(toolbar, text="Category Chart", command=self.show_chart).pack(side="right")

        table_frame = ttk.Frame(self.root, padding=(16, 4))
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "title", "amount", "category", "expense_date", "notes")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)
        headings = {"id": "ID", "title": "Description", "amount": "Amount (₹)",
                    "category": "Category", "expense_date": "Date", "notes": "Notes"}
        widths = {"id": 45, "title": 190, "amount": 110, "category": 140,
                  "expense_date": 120, "notes": 220}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        footer = ttk.Frame(self.root, padding=(16, 10))
        footer.pack(fill="x")
        self.total_label = ttk.Label(footer, text="Total expenses: ₹0.00",
                                     font=("Arial", 12, "bold"))
        self.total_label.pack(side="left")
        self.count_label = ttk.Label(footer, text="Transactions: 0")
        self.count_label.pack(side="right")

    def validate_form(self):
        title = self.title_var.get().strip()
        amount_text = self.amount_var.get().strip()
        category = self.category_var.get().strip()
        date_text = self.date_var.get().strip()
        notes = self.notes_var.get().strip()

        if not title:
            messagebox.showwarning("Missing information", "Please enter a description.")
            return None
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid amount", "Enter a number greater than zero.")
            return None
        try:
            datetime.strptime(date_text, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Invalid date", "Use the date format YYYY-MM-DD.")
            return None
        if category not in CATEGORIES:
            messagebox.showwarning("Invalid category", "Please choose a listed category.")
            return None
        return (title, amount, category, date_text, notes)

    def add_expense(self):
        values = self.validate_form()
        if not values:
            return
        self.conn.execute(
            "INSERT INTO expenses (title, amount, category, expense_date, notes) VALUES (?, ?, ?, ?, ?)",
            values)
        self.conn.commit()
        self.clear_form()
        self.load_expenses()
        messagebox.showinfo("Saved", "Expense added successfully.")

    def update_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("Select a record", "Choose an expense from the table first.")
            return
        values = self.validate_form()
        if not values:
            return
        self.conn.execute(
            """UPDATE expenses SET title=?, amount=?, category=?, expense_date=?, notes=?
               WHERE id=?""", (*values, self.selected_id))
        self.conn.commit()
        self.clear_form()
        self.load_expenses()
        messagebox.showinfo("Updated", "Expense updated successfully.")

    def delete_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("Select a record", "Choose an expense from the table first.")
            return
        if messagebox.askyesno("Confirm delete", "Delete the selected expense?"):
            self.conn.execute("DELETE FROM expenses WHERE id=?", (self.selected_id,))
            self.conn.commit()
            self.clear_form()
            self.load_expenses()

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        row = self.tree.item(selection[0], "values")
        self.selected_id = int(row[0])
        self.title_var.set(row[1])
        self.amount_var.set(row[2])
        self.category_var.set(row[3])
        self.date_var.set(row[4])
        self.notes_var.set(row[5])

    def clear_form(self):
        self.selected_id = None
        self.title_var.set("")
        self.amount_var.set("")
        self.category_var.set(CATEGORIES[0])
        self.date_var.set(date.today().isoformat())
        self.notes_var.set("")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def load_expenses(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_var.get().strip()
        category = self.filter_var.get()
        query = """SELECT id, title, amount, category, expense_date, notes
                   FROM expenses WHERE (title LIKE ? OR notes LIKE ?)"""
        params = [f"%{search}%", f"%{search}%"]
        if category != "All":
            query += " AND category=?"
            params.append(category)
        query += " ORDER BY expense_date DESC, id DESC"

        rows = self.conn.execute(query, params).fetchall()
        for row in rows:
            display = (row[0], row[1], f"{row[2]:.2f}", row[3], row[4], row[5])
            self.tree.insert("", "end", values=display)

        total = sum(float(row[2]) for row in rows)
        self.total_label.config(text=f"Total expenses (filtered): ₹{total:,.2f}")
        self.count_label.config(text=f"Transactions: {len(rows)}")

    def show_chart(self):
        rows = self.conn.execute(
            "SELECT category, SUM(amount) FROM expenses GROUP BY category ORDER BY SUM(amount) DESC"
        ).fetchall()
        if not rows:
            messagebox.showinfo("No data", "Add some expenses before viewing the chart.")
            return
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            messagebox.showerror("Matplotlib required",
                                 "Install chart support with: pip install matplotlib")
            return
        labels = [row[0] for row in rows]
        amounts = [row[1] for row in rows]
        plt.figure(figsize=(8, 5))
        plt.pie(amounts, labels=labels, autopct="%1.1f%%", startangle=90)
        plt.title("Expenses by Category")
        plt.tight_layout()
        plt.show()

    def close(self):
        self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
