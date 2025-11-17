import tkinter as tk
from tkinter import messagebox
import json
import os
import datetime

DB_FILE = "items_db.json"
BILLS_FOLDER = "bills"
# ------------------ LOAD ITEM DATABASE ------------------

def load_items():
    with open(DB_FILE, "r") as f:
        return json.load(f)
# ------------------ BILLING SYSTEM LOGIC ------------------
class BillingSystem:
    def __init__(self):
        self.items_db = load_items()
        self.bill_items = []

    def find_item(self, name):
        for item in self.items_db:
            if item["name"].lower() == name.lower():
                return item
        return None

    def add_item(self, name, qty):
        item = self.find_item(name)
        if not item:
            messagebox.showerror("Error", "Item not found in database!")
            return False
        line_total = item["price"] * qty
        tax_amt = (item["tax"] / 100) * line_total
        self.bill_items.append({
            "name": item["name"],
            "price": item["price"],
            "qty": qty,
            "tax": item["tax"],
            "line_total": line_total,
            "tax_amount": tax_amt
        })
        return True

    def delete_item(self, name):
        self.bill_items = [i for i in self.bill_items if i["name"].lower() != name.lower()]

    def totals(self):
        subtotal = sum(i["line_total"] for i in self.bill_items)
        total_tax = sum(i["tax_amount"] for i in self.bill_items)
        grand_total = subtotal + total_tax
        return subtotal, total_tax, grand_total

    def generate_bill_text(self, customer):
        subtotal, tax, total = self.totals()
        bill = "========= CUSTOMER BILL =========\n"
        bill += f"Date: {datetime.datetime.now()}\n"
        bill += f"Customer: {customer}\n"
        bill += "----------------------------------\n"
        for i in self.bill_items:
            bill += f"{i['name']} x{i['qty']} = {i['line_total']:.2f} (Tax {i['tax']}%)\n"
        bill += "----------------------------------\n"
        bill += f"Subtotal: {subtotal:.2f}\n"
        bill += f"Tax: {tax:.2f}\n"
        bill += f"Total: {total:.2f}\n"
        bill += "==================================\n"
        return bill

    def save_bill(self, bill_text):
        os.makedirs(BILLS_FOLDER, exist_ok=True)
        filename = f"{BILLS_FOLDER}/bill_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, "w") as f:
            f.write(bill_text)
        return filename
# ------------------ TKINTER APP ------------------
class BillingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Retail Billing System")
        self.sys = BillingSystem()

        tk.Label(root, text="Item Name:").grid(row=0, column=0)
        tk.Label(root, text="Quantity:").grid(row=1, column=0)
        tk.Label(root, text="Customer Name:").grid(row=2, column=0)

        self.entry_name = tk.Entry(root)
        self.entry_qty = tk.Entry(root)
        self.entry_customer = tk.Entry(root)

        self.entry_name.grid(row=0, column=1)
        self.entry_qty.grid(row=1, column=1)
        self.entry_customer.grid(row=2, column=1)

        tk.Button(root, text="Add Item", command=self.add).grid(row=3, column=0, pady=5)
        tk.Button(root, text="Delete Item", command=self.delete).grid(row=3, column=1, pady=5)
        tk.Button(root, text="Generate Bill", command=self.generate).grid(row=4, column=0, columnspan=2)

        self.display = tk.Text(root, width=50, height=20)
        self.display.grid(row=5, column=0, columnspan=2)

    def update_display(self):
        subtotal, tax, total = self.sys.totals()
        text = f"Subtotal: {subtotal:.2f}\nTax: {tax:.2f}\nTotal: {total:.2f}"
        self.display.delete("1.0", tk.END)
        self.display.insert(tk.END, text)

    def add(self):
        try:
            name = self.entry_name.get()
            qty = int(self.entry_qty.get())
            if self.sys.add_item(name, qty):
                self.update_display()
        except:
            messagebox.showerror("Error", "Invalid quantity!")

    def delete(self):
        name = self.entry_name.get()
        self.sys.delete_item(name)
        self.update_display()

    def generate(self):
        customer = self.entry_customer.get()
        bill_text = self.sys.generate_bill_text(customer)
        path = self.sys.save_bill(bill_text)

        self.display.delete("1.0", tk.END)
        self.display.insert(tk.END, bill_text)

        messagebox.showinfo("Bill Saved", f"Bill saved as:\n{path}")

        #CLOSE THE APP COMPLETELY AFTER BILL
        self.root.destroy()
# ------------------ MAIN ------------------
root = tk.Tk()
app = BillingApp(root)
root.mainloop()
