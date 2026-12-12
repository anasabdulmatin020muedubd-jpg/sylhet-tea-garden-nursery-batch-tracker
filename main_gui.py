# ==============================================================================
# FILE 3: main_gui.py
# PURPOSE: Main entry point. Builds the Graphical User Interface (GUI) with
#          Python's built-in tkinter module and connects UI events to backend
#          OOP classes and CSV/TXT file storage.
# ==============================================================================

import tkinter as tk                         # Built-in GUI toolkit
from tkinter import messagebox               # Pop-up dialogs for alerts/errors
from models import EstateManager, InvalidBatchError
from storage import TeaStorage


class TeaLeafGUI:
    """Desktop GUI controller for TeaLeaf Pro."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("TeaLeaf Pro — Sylhet Tea Garden Batch Quality Tracker")
        self.root.geometry("920x620")
        self.root.configure(bg="#ECFDF5")    # Soft tea-leaf mint background

        # Create OOP backend manager and file storage handler
        self.manager = EstateManager()
        self.storage = TeaStorage()

        # Load saved batches from 'tea_batches.csv' when app launches
        self.storage.load_batches(self.manager)

        # Build widgets and populate initial dashboard view
        self._build_widgets()
        self.refresh_table()

    def _build_widgets(self):
        """Creates labels, entry boxes, checkbox, buttons, and report text area."""
        # Top Title Banner
        banner = tk.Label(
            self.root,
            text="TeaLeaf Pro — Sylhet Tea Garden Batch Quality & Yield Tracker",
            font=("Segoe UI", 15, "bold"),
            bg="#065F46",
            fg="white",
            pady=12,
        )
        banner.pack(fill=tk.X)

        # Summary KPI Strip
        self.summary_var = tk.StringVar()
        summary_bar = tk.Label(
            self.root,
            textvariable=self.summary_var,
            font=("Segoe UI", 10, "bold"),
            bg="#D1FAE5",
            fg="#064E3B",
            pady=8,
        )
        summary_bar.pack(fill=tk.X, padx=14, pady=(10, 6))

        # Main Split Container
        container = tk.Frame(self.root, bg="#ECFDF5")
        container.pack(fill=tk.BOTH, expand=True, padx=14, pady=6)

        # Left Panel: Batch Entry Form
        form_box = tk.LabelFrame(
            container,
            text=" Register Harvest Batch ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#065F46",
            padx=12,
            pady=10,
        )
        form_box.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))

        tk.Label(form_box, text="Batch ID (e.g. B101):", bg="white").grid(row=0, column=0, sticky="w", pady=3)
        self.entry_batch_id = tk.Entry(form_box, width=20)
        self.entry_batch_id.grid(row=0, column=1, pady=3)

        tk.Label(form_box, text="Garden Section:", bg="white").grid(row=1, column=0, sticky="w", pady=3)
        self.entry_section = tk.Entry(form_box, width=20)
        self.entry_section.grid(row=1, column=1, pady=3)

        tk.Label(form_box, text="Green Leaf (kg):", bg="white").grid(row=2, column=0, sticky="w", pady=3)
        self.entry_green_kg = tk.Entry(form_box, width=20)
        self.entry_green_kg.grid(row=2, column=1, pady=3)

        tk.Label(form_box, text="Moisture (%):", bg="white").grid(row=3, column=0, sticky="w", pady=3)
        self.entry_moisture = tk.Entry(form_box, width=20)
        self.entry_moisture.grid(row=3, column=1, pady=3)

        tk.Label(form_box, text="Base Rate (Tk/kg):", bg="white").grid(row=4, column=0, sticky="w", pady=3)
        self.entry_rate = tk.Entry(form_box, width=20)
        self.entry_rate.grid(row=4, column=1, pady=3)

        tk.Label(form_box, text="Export Port (if Export):", bg="white").grid(row=5, column=0, sticky="w", pady=3)
        self.entry_port = tk.Entry(form_box, width=20)
        self.entry_port.insert(0, "Chattogram Export Hub")
        self.entry_port.grid(row=5, column=1, pady=3)

        # BooleanVar tracks whether the Export Clonal checkbox is checked
        self.export_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            form_box,
            text="Export Clonal Batch (+15% Rate)",
            variable=self.export_var,
            bg="white",
            font=("Segoe UI", 9, "bold"),
        ).grid(row=6, column=0, columnspan=2, sticky="w", pady=(6, 8))

        # Action Buttons bound via 'command=' to event handler methods
        tk.Button(
            form_box,
            text="Save Batch & Update CSV",
            bg="#047857",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            pady=5,
            command=self.on_add_batch,
        ).grid(row=7, column=0, columnspan=2, sticky="ew", pady=(0, 6))

        tk.Button(
            form_box,
            text="Export TXT Dispatch Note",
            bg="#1D4ED8",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            pady=5,
            command=self.on_export_dispatch,
        ).grid(row=8, column=0, columnspan=2, sticky="ew")

        # Right Panel: Live Batch Ledger Display
        ledger_box = tk.LabelFrame(
            container,
            text=" Processed Batches, Quality Grades & Valuation ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#065F46",
            padx=12,
            pady=10,
        )
        ledger_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.display_area = tk.Text(
            ledger_box,
            font=("Consolas", 9),
            bg="#F8FAFC",
            fg="#0F172A",
            state=tk.DISABLED,
        )
        self.display_area.pack(fill=tk.BOTH, expand=True)

    def on_add_batch(self):
        """Reads GUI inputs, validates types/rules, registers batch, and saves CSV."""
        try:
            batch_id = self.entry_batch_id.get()
            section = self.entry_section.get()

            # Convert string inputs from Entry widgets into float values
            green_kg = float(self.entry_green_kg.get())
            moisture = float(self.entry_moisture.get())
            rate = float(self.entry_rate.get())

            is_export = self.export_var.get()
            port = self.entry_port.get()

            # Register batch in EstateManager OOP object
            self.manager.register_batch(
                batch_id=batch_id,
                section=section,
                green_leaf_kg=green_kg,
                moisture_pct=moisture,
                base_rate_per_kg=rate,
                is_export=is_export,
                destination_port=port,
            )

            # Persist changes immediately to tea_batches.csv
            self.storage.save_batches(self.manager)

            # Clear input fields for next entry
            self.entry_batch_id.delete(0, tk.END)
            self.entry_section.delete(0, tk.END)
            self.entry_green_kg.delete(0, tk.END)
            self.entry_moisture.delete(0, tk.END)
            self.entry_rate.delete(0, tk.END)
            self.export_var.set(False)

            self.refresh_table()
            messagebox.showinfo("Batch Saved", f"Batch '{batch_id.strip().upper()}' saved to tea_batches.csv!")

        except ValueError as e:
            # Catches non-numeric entries in float() or empty/duplicate IDs
            messagebox.showerror("Input Error", f"Invalid input: {e}")
        except InvalidBatchError as e:
            # Catches custom domain errors (negative weight, invalid moisture %, non-positive rate)
            messagebox.showerror("Batch Rule Error", str(e))

    def on_export_dispatch(self):
        """Exports a formatted dispatch_note.txt report using TeaStorage."""
        filename = self.storage.export_dispatch_note(self.manager)
        messagebox.showinfo("Dispatch Note Created", f"Report exported successfully to '{filename}'.")

    def refresh_table(self):
        """Updates summary bar and redraws the batch table inside the GUI."""
        total_green = self.manager.get_total_green_leaf()
        total_made = self.manager.get_total_made_tea()
        total_val = self.manager.get_total_valuation()
        avg_rate = self.manager.get_average_rate_per_kg()

        self.summary_var.set(
            f"Green Leaf: {total_green:.1f} kg   |   "
            f"Made Tea: {total_made:.2f} kg   |   "
            f"Avg Rate: {avg_rate:.2f} Tk/kg   |   "
            f"Total Value: {total_val:.2f} Tk"
        )

        # Unlock Text widget temporarily to update lines
        self.display_area.config(state=tk.NORMAL)
        self.display_area.delete("1.0", tk.END)

        header = f"{'ID':<7} {'Section':<13} {'Type':<14} {'Made(kg)':>8} {'Grade':<14} {'Value(Tk)':>11}\n"
        self.display_area.insert(tk.END, header)
        self.display_area.insert(tk.END, "-" * 74 + "\n")

        if not self.manager.batches:
            self.display_area.insert(tk.END, "\nNo tea batches logged yet. Enter batch details on the left!")
        else:
            for batch in self.manager.batches.values():
                line = (
                    f"{batch.batch_id:<7} {batch.section:<13} {batch.batch_type:<14} "
                    f"{batch.get_made_tea_kg():>8.2f} {batch.get_quality_grade():<14} "
                    f"{batch.get_batch_value():>11.2f}\n"
                )
                self.display_area.insert(tk.END, line)

        # Lock Text widget so users cannot manually edit table output
        self.display_area.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = TeaLeafGUI(root)
    root.mainloop()