# ==============================================================================
# FILE 2: storage.py
# PURPOSE: Saves and loads tea batch records using CSV files, handles missing
#          files via FileNotFoundError, and exports a formatted dispatch report.
# ==============================================================================

import csv                         # Built-in Python module for CSV reading/writing
from datetime import datetime      # Built-in module for timestamping dispatch notes
from models import EstateManager, TeaBatch, ExportTeaBatch


class TeaStorage:
    """Handles reading/writing batch data to CSV and exporting TXT dispatch notes."""

    def __init__(
        self,
        csv_filename: str = "tea_batches.csv",
        dispatch_filename: str = "dispatch_note.txt",
    ):
        self.csv_filename = csv_filename
        self.dispatch_filename = dispatch_filename

    def save_batches(self, manager: EstateManager):
        """Writes all registered batches from EstateManager into tea_batches.csv."""
        # 'with open(..., "w")' opens file in write mode and closes it automatically
        # newline="" prevents extra blank lines when writing CSV files
        with open(self.csv_filename, mode="w", newline="", encoding="utf-8") as csvfile:
            fieldnames = [
                "batch_id",
                "section",
                "batch_type",
                "green_leaf_kg",
                "moisture_pct",
                "base_rate_per_kg",
                "destination_port",
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            # Loop over every batch object in manager.batches dictionary
            for batch in manager.batches.values():
                # Check if object is an ExportTeaBatch using isinstance()
                port = batch.destination_port if isinstance(batch, ExportTeaBatch) else "Local Auction"
                writer.writerow({
                    "batch_id": batch.batch_id,
                    "section": batch.section,
                    "batch_type": batch.batch_type,
                    "green_leaf_kg": batch.green_leaf_kg,
                    "moisture_pct": batch.moisture_pct,
                    "base_rate_per_kg": batch.rate_per_kg,
                    "destination_port": port,
                })

    def load_batches(self, manager: EstateManager):
        """Loads existing batches from CSV on startup; creates file if missing."""
        # Exception handling: catches FileNotFoundError on the very first run
        try:
            with open(self.csv_filename, mode="r", newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    # Equality '==' checks whether batch_type is Export Clonal
                    is_export = row["batch_type"] == "Export Clonal"
                    manager.register_batch(
                        batch_id=row["batch_id"],
                        section=row["section"],
                        green_leaf_kg=float(row["green_leaf_kg"]),
                        moisture_pct=float(row["moisture_pct"]),
                        base_rate_per_kg=float(row["base_rate_per_kg"]),
                        is_export=is_export,
                        destination_port=row.get("destination_port", "Chattogram Export Hub"),
                    )
        except FileNotFoundError:
            # If tea_batches.csv does not exist yet, create an empty CSV with headers
            self.save_batches(manager)

    def export_dispatch_note(self, manager: EstateManager) -> str:
        """Generates a formatted text dispatch report (dispatch_note.txt)."""
        timestamp = datetime.now().strftime("%d %B %Y, %I:%M %p")
        total_green = manager.get_total_green_leaf()
        total_made = manager.get_total_made_tea()
        total_value = manager.get_total_valuation()
        avg_rate = manager.get_average_rate_per_kg()

        with open(self.dispatch_filename, mode="w", encoding="utf-8") as txtfile:
            # String repetition '*' creates clean visual dividers
            txtfile.write("=" * 74 + "\n")
            txtfile.write(f"   {TeaBatch.estate_name.upper()} - BATCH DISPATCH NOTE\n")
            txtfile.write(f"   Generated On: {timestamp}\n")
            txtfile.write("=" * 74 + "\n\n")

            txtfile.write(f"Total Green Leaf Logged : {total_green:.2f} kg\n")
            txtfile.write(f"Total Made Tea Yield    : {total_made:.2f} kg (Yield Ratio: {TeaBatch.made_tea_yield_ratio * 100:.0f}%)\n")
            txtfile.write(f"Weighted Avg Tea Rate   : {avg_rate:.2f} Tk / kg\n")
            txtfile.write(f"Total Estimated Value   : {total_value:.2f} Taka\n")
            txtfile.write("-" * 74 + "\n")

            # f-string width/alignment specifiers (< left, > right) align columns neatly
            txtfile.write(f"{'ID':<8} {'Section':<14} {'Type':<14} {'Made(kg)':>9} {'Grade':<14} {'Value(Tk)':>11}\n")
            txtfile.write("-" * 74 + "\n")

            for batch in manager.batches.values():
                made_kg = batch.get_made_tea_kg()
                grade = batch.get_quality_grade()
                val = batch.get_batch_value()
                txtfile.write(
                    f"{batch.batch_id:<8} {batch.section:<14} {batch.batch_type:<14} "
                    f"{made_kg:>9.2f} {grade:<14} {val:>11.2f}\n"
                )

            txtfile.write("=" * 74 + "\n")
            txtfile.write("Prepared using TeaLeaf Pro (Python OOP & File Handling System)\n")

        return self.dispatch_filename