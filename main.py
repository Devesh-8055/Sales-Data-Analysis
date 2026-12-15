"""
main.py
Sales Data Analysis - the window (GUI) of the project.

Run this file to start the application:
    python main.py

Technologies: Python, Tkinter (GUI), SQLite (database),
              pandas (calculations), matplotlib (charts)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import analysis
import database

CATEGORIES = ["Electronics", "Grocery", "Clothing", "Home & Kitchen", "Stationery", "Other"]

# Colours used in the interface (change them to restyle the app)
BG = "#f4f6f8"
HEADER = "#2c3e50"
GREEN = "#27ae60"
BLUE = "#2980b9"
ORANGE = "#e67e22"
RED = "#c0392b"
GREY = "#7f8c8d"
FONT = "Arial"


# ---------------------------------------------------------------
# SMALL HELPER FUNCTIONS FOR THE LOOK OF THE APP
# ---------------------------------------------------------------
def make_button(parent, text, color, command):
    return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                     activebackground=color, activeforeground="white",
                     relief="flat", font=(FONT, 10, "bold"),
                     padx=14, pady=6, cursor="hand2")


def make_card(parent, title, color):
    """A coloured box with a title and a big number. Returns (box, number_label)."""
    box = tk.Frame(parent, bg=color, padx=15, pady=10)
    tk.Label(box, text=title, bg=color, fg="white", font=(FONT, 10)).pack(anchor="w")
    value = tk.Label(box, text="0.00", bg=color, fg="white", font=(FONT, 20, "bold"))
    value.pack(anchor="w")
    return box, value


# ---------------------------------------------------------------
# APPLICATION
# ---------------------------------------------------------------
class SalesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sales Data Analysis")
        self.root.geometry("1000x740")
        self.root.minsize(940, 680)
        self.root.configure(bg=BG)

        self.conn = database.connect_db()
        self.selected_id = None   # id of the record chosen for edit/delete
        self.canvas = None        # the chart currently shown

        self.setup_styles()
        self.build_header()
        self.build_status_bar()
        self.build_tabs()

        self.load_sales()
        self.update_summary()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- Look and feel ----------
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel", background="white", font=(FONT, 10))
        style.configure("Card.TLabelframe", background="white", relief="flat")
        style.configure("Card.TLabelframe.Label", background="white",
                        foreground=HEADER, font=(FONT, 11, "bold"))
        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", font=(FONT, 11, "bold"), padding=[18, 8])
        style.configure("Treeview", rowheight=26, font=(FONT, 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"),
                        background=HEADER, foreground="white")
        style.map("Treeview.Heading", background=[("active", HEADER)])
        style.map("Treeview", background=[("selected", BLUE)],
                  foreground=[("selected", "white")])

        # Small fix so the striped rows show correctly on some Windows versions
        def fixed_map(option):
            return [e for e in style.map("Treeview", query_opt=option)
                    if e[:2] != ("!disabled", "!selected")]
        style.map("Treeview", foreground=fixed_map("foreground"),
                  background=fixed_map("background"))

    def build_header(self):
        header = tk.Frame(self.root, bg=HEADER, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="Sales Data Analysis", bg=HEADER, fg="white",
                 font=(FONT, 20, "bold")).pack()
        tk.Label(header, text="Record, manage and analyze your sales",
                 bg=HEADER, fg="#bdc3c7", font=(FONT, 10)).pack()

    def build_status_bar(self):
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status_var, bg=HEADER, fg="white",
                 anchor="w", padx=10, pady=4, font=(FONT, 9)).pack(fill="x", side="bottom")

    def build_tabs(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=8)

        self.records_tab = tk.Frame(self.notebook, bg=BG)
        self.analysis_tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(self.records_tab, text="  Sales Records  ")
        self.notebook.add(self.analysis_tab, text="  Analysis & Charts  ")

        self.build_records_tab()
        self.build_analysis_tab()
        # Redraw the charts every time the Analysis tab is opened
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

    # ============================================================
    # TAB 1 : SALES RECORDS
    # ============================================================
    def build_records_tab(self):
        tab = self.records_tab

        # --- three coloured summary cards ---
        cards = tk.Frame(tab, bg=BG)
        cards.pack(fill="x", padx=5, pady=(8, 2))
        for col in range(3):
            cards.columnconfigure(col, weight=1)
        card1, self.month_value = make_card(cards, "Sales This Month", GREEN)
        card1.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        card2, self.all_value = make_card(cards, "All-Time Sales", BLUE)
        card2.grid(row=0, column=1, sticky="ew", padx=6)
        card3, self.count_value = make_card(cards, "Total Records", ORANGE)
        card3.grid(row=0, column=2, sticky="ew", padx=(6, 0))

        # --- month chooser ---
        chooser = tk.Frame(tab, bg=BG)
        chooser.pack(fill="x", padx=5, pady=(2, 0))
        tk.Label(chooser, text="Show total for month (YYYY-MM):", bg=BG,
                 font=(FONT, 10)).pack(side="left")
        self.month_var = tk.StringVar(value=datetime.now().strftime("%Y-%m"))
        ttk.Entry(chooser, textvariable=self.month_var, width=10).pack(side="left", padx=6)
        make_button(chooser, "Show", GREEN, self.update_summary).pack(side="left")

        # --- form ---
        form = ttk.LabelFrame(tab, text="  Sale Details  ", style="Card.TLabelframe", padding=12)
        form.pack(fill="x", padx=5, pady=10)

        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.product_var = tk.StringVar()
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.qty_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.live_total_var = tk.StringVar(value="0.00")

        ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.date_var, width=14).grid(row=1, column=0, padx=(0, 12), pady=(0, 8))

        ttk.Label(form, text="Product").grid(row=0, column=1, sticky="w")
        ttk.Entry(form, textvariable=self.product_var, width=20).grid(row=1, column=1, padx=(0, 12), pady=(0, 8))

        ttk.Label(form, text="Category").grid(row=0, column=2, sticky="w")
        ttk.Combobox(form, textvariable=self.category_var, values=CATEGORIES,
                     state="readonly", width=15).grid(row=1, column=2, padx=(0, 12), pady=(0, 8))

        ttk.Label(form, text="Quantity").grid(row=0, column=3, sticky="w")
        ttk.Entry(form, textvariable=self.qty_var, width=8).grid(row=1, column=3, padx=(0, 12), pady=(0, 8))

        ttk.Label(form, text="Unit Price").grid(row=0, column=4, sticky="w")
        ttk.Entry(form, textvariable=self.price_var, width=11).grid(row=1, column=4, padx=(0, 12), pady=(0, 8))

        ttk.Label(form, text="Total (auto)").grid(row=0, column=5, sticky="w")
        ttk.Label(form, textvariable=self.live_total_var,
                  font=(FONT, 12, "bold")).grid(row=1, column=5, sticky="w", pady=(0, 8))

        # The total updates by itself while the user types quantity and price
        self.qty_var.trace_add("write", self.show_live_total)
        self.price_var.trace_add("write", self.show_live_total)

        buttons = tk.Frame(form, bg="white")
        buttons.grid(row=2, column=0, columnspan=6, sticky="w", pady=(4, 0))
        make_button(buttons, "Add", GREEN, self.add_sale).pack(side="left", padx=(0, 8))
        make_button(buttons, "Update", BLUE, self.update_sale).pack(side="left", padx=8)
        make_button(buttons, "Delete", RED, self.delete_sale).pack(side="left", padx=8)
        make_button(buttons, "Clear", GREY, self.clear_form).pack(side="left", padx=8)

        # --- history table ---
        history = ttk.LabelFrame(tab, text="  Sales History  ", style="Card.TLabelframe", padding=10)
        history.pack(fill="both", expand=True, padx=5, pady=(0, 6))

        top = tk.Frame(history, bg="white")
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Filter by category:").pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        box = ttk.Combobox(top, textvariable=self.filter_var, values=["All"] + CATEGORIES,
                           state="readonly", width=16)
        box.pack(side="left", padx=8)
        box.bind("<<ComboboxSelected>>", lambda e: self.load_sales())

        # extra buttons on the right side of the filter row
        make_button(top, "Delete All", RED, self.delete_all).pack(side="right", padx=(8, 0))
        make_button(top, "Export CSV", BLUE, self.export_csv).pack(side="right", padx=8)
        make_button(top, "Load Sample Data", ORANGE, self.load_sample).pack(side="right", padx=8)

        area = tk.Frame(history, bg="white")
        area.pack(fill="both", expand=True)
        columns = ("id", "date", "product", "category", "quantity", "unit_price", "total")
        headings = ("ID", "Date", "Product", "Category", "Quantity", "Unit Price", "Total")
        widths = (45, 100, 180, 120, 80, 95, 110)
        self.table = ttk.Treeview(area, columns=columns, show="headings", height=7)
        for col, head, width in zip(columns, headings, widths):
            self.table.heading(col, text=head)
            self.table.column(col, width=width, anchor="center")
        self.table.tag_configure("odd", background="#eef3f7")
        self.table.tag_configure("even", background="white")
        self.table.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(area, orient="vertical", command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.bind("<<TreeviewSelect>>", self.on_row_select)

    # ============================================================
    # TAB 2 : ANALYSIS & CHARTS
    # ============================================================
    def build_analysis_tab(self):
        tab = self.analysis_tab

        top = tk.Frame(tab, bg=BG)
        top.pack(fill="x", padx=5, pady=10)
        tk.Label(top, text="Choose chart:", bg=BG, font=(FONT, 10, "bold")).pack(side="left")
        self.chart_var = tk.StringVar(value=analysis.CHART_NAMES[0])
        box = ttk.Combobox(top, textvariable=self.chart_var, values=analysis.CHART_NAMES,
                           state="readonly", width=26)
        box.pack(side="left", padx=8)
        box.bind("<<ComboboxSelected>>", lambda e: self.refresh_analysis())

        middle = tk.Frame(tab, bg=BG)
        middle.pack(fill="both", expand=True, padx=5, pady=(0, 6))

        # left side : key numbers
        stats = ttk.LabelFrame(middle, text="  Key Numbers  ", style="Card.TLabelframe", padding=12)
        stats.pack(side="left", fill="y", padx=(0, 8))
        self.stat_labels = {}
        names = ["Total Revenue", "Total Orders", "Units Sold", "Average Sale Value",
                 "Best Product", "Best Category", "Best Month"]
        for number, name in enumerate(names):
            ttk.Label(stats, text=name, foreground=GREY).grid(row=number * 2, column=0, sticky="w")
            value = ttk.Label(stats, text="-", font=(FONT, 12, "bold"), foreground=HEADER)
            value.grid(row=number * 2 + 1, column=0, sticky="w", pady=(0, 10))
            self.stat_labels[name] = value

        # right side : the chart
        self.chart_area = ttk.LabelFrame(middle, text="  Chart  ", style="Card.TLabelframe", padding=8)
        self.chart_area.pack(side="left", fill="both", expand=True)

    def refresh_analysis(self):
        """Read the data with pandas, update key numbers and draw the chosen chart."""
        df = analysis.load_dataframe(self.conn)

        stats = analysis.summary_stats(df)
        for name, label in self.stat_labels.items():
            label.config(text=stats[name] if stats else "-")

        figure = analysis.make_chart(self.chart_var.get(), df)
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
        self.canvas = FigureCanvasTkAgg(figure, master=self.chart_area)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def on_tab_change(self, event):
        if self.notebook.index("current") == 1:
            self.refresh_analysis()

    # ============================================================
    # HELPER FUNCTIONS
    # ============================================================
    def show_live_total(self, *args):
        try:
            total = int(self.qty_var.get()) * float(self.price_var.get())
            self.live_total_var.set(f"{total:,.2f}")
        except ValueError:
            self.live_total_var.set("0.00")

    def get_valid_input(self):
        """Check the form. Returns a tuple if everything is right, otherwise None."""
        date_text = self.date_var.get().strip()
        product = self.product_var.get().strip()
        category = self.category_var.get()

        try:
            datetime.strptime(date_text, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Wrong Date", "Please enter date as YYYY-MM-DD.")
            return None

        if product == "":
            messagebox.showerror("Missing Product", "Please enter the product name.")
            return None

        try:
            quantity = int(self.qty_var.get().strip())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Wrong Quantity", "Quantity must be a whole number greater than 0.")
            return None

        try:
            price = float(self.price_var.get().strip())
            if price <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Wrong Price", "Unit price must be a number greater than 0.")
            return None

        return date_text, product, category, quantity, price

    def clear_form(self):
        self.selected_id = None
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.product_var.set("")
        self.category_var.set(CATEGORIES[0])
        self.qty_var.set("")
        self.price_var.set("")
        self.table.selection_remove(self.table.selection())

    def load_sales(self):
        """Fill the history table (newest first, optionally one category only)."""
        for row in self.table.get_children():
            self.table.delete(row)
        rows = database.get_sales(self.conn, self.filter_var.get())
        for number, r in enumerate(rows):
            tag = "even" if number % 2 == 0 else "odd"
            self.table.insert("", "end", tags=(tag,),
                              values=(r[0], r[1], r[2], r[3], r[4], f"{r[5]:,.2f}", f"{r[6]:,.2f}"))

    def on_row_select(self, event):
        selected = self.table.selection()
        if not selected:
            return
        sale_id = self.table.item(selected[0])["values"][0]
        row = database.get_sale(self.conn, sale_id)   # read the exact values from the database
        if row is None:
            return
        self.selected_id = row[0]
        self.date_var.set(row[1])
        self.product_var.set(row[2])
        self.category_var.set(row[3])
        self.qty_var.set(str(row[4]))
        self.price_var.set(str(row[5]))
        self.status_var.set(f"Selected record number {row[0]}. You can edit or delete it.")

    def update_summary(self):
        """Refresh the three coloured cards."""
        month = self.month_var.get().strip()
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            messagebox.showerror("Wrong Month", "Please enter month as YYYY-MM (example: 2026-12).")
            return
        month_total, all_total, count = database.get_totals(self.conn, month)
        self.month_value.config(text=f"{month_total:,.2f}")
        self.all_value.config(text=f"{all_total:,.2f}")
        self.count_value.config(text=f"{count:,}")
        self.status_var.set(f"Sales in {month}: {month_total:,.2f}")

    def refresh_all(self):
        self.load_sales()
        self.update_summary()
        self.clear_form()

    # ============================================================
    # MAIN ACTIONS
    # ============================================================
    def add_sale(self):
        data = self.get_valid_input()
        if data is None:
            return
        database.add_sale(self.conn, *data)
        self.refresh_all()
        self.status_var.set("Sale added successfully.")

    def update_sale(self):
        if self.selected_id is None:
            messagebox.showwarning("No Selection", "Click a record in the history first.")
            return
        data = self.get_valid_input()
        if data is None:
            return
        database.update_sale(self.conn, self.selected_id, *data)
        self.refresh_all()
        self.status_var.set("Sale updated successfully.")

    def delete_sale(self):
        if self.selected_id is None:
            messagebox.showwarning("No Selection", "Click a record in the history first.")
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete this record?"):
            database.delete_sale(self.conn, self.selected_id)
            self.refresh_all()
            self.status_var.set("Record deleted.")

    def load_sample(self):
        if messagebox.askyesno("Sample Data",
                               "Add 200 sample sales records (last 12 months) for testing?"):
            count = database.load_sample_data(self.conn)
            self.refresh_all()
            self.status_var.set(f"{count} sample records added. Open the Analysis tab to see charts.")

    def delete_all(self):
        if messagebox.askyesno("Delete All",
                               "This will remove ALL sales records permanently.\nContinue?"):
            database.delete_all(self.conn)
            self.refresh_all()
            self.status_var.set("All records deleted.")

    def export_csv(self):
        df = analysis.load_dataframe(self.conn)
        if df.empty:
            messagebox.showinfo("Nothing to Export", "There are no sales records yet.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile="sales_report.csv")
        if not path:
            return
        df["date"] = df["date"].dt.strftime("%Y-%m-%d")
        df.to_csv(path, index=False)
        self.status_var.set(f"Exported {len(df)} records to {path}")

    def on_close(self):
        self.conn.close()
        self.root.destroy()


# ---------------------------------------------------------------
# START THE PROGRAM
# ---------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    SalesApp(root)
    root.mainloop()
