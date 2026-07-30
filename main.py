import csv
import tkinter as tk
import hashlib
from tkinter import messagebox, filedialog
from pathlib import Path
from statistics import mean, median
from parser import extract_listings, count_area_buckets


class ApartmentCounterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("OLX Apartment Counter")
        self.root.geometry("700x550")
        self.root.resizable(False, False)
        self.scanned_page_hashes: set[str] = set()
        self.bucket_limits = [20, 40, 60, 80, 100, 150]

        self.total_counts = {
            bucket_name: 0
            for bucket_name in self.build_bucket_names()
        }

        self.pages_scanned = 0
        self.all_listings = []
        self.scan_history: list[dict] = []

        self.create_interface()
        self.update_results()

        self.root.bind_all("<Control-z>", self.undo_last_scan)

    def build_bucket_names(self) -> list[str]:
        limits = self.bucket_limits

        names = [f"Up to {limits[0]} m²"]

        for lower, upper in zip(limits, limits[1:]):
            names.append(f"{lower} – {upper} m²")

        names.append(f"Over {limits[-1]} m²")

        return names

    def get_bucket_name(self, area: float) -> str:
        bucket_names = self.build_bucket_names()

        for index, limit in enumerate(self.bucket_limits):
            if area <= limit:
                return bucket_names[index]

        return bucket_names[-1]
        
    def calculate_bucket_statistics(self) -> dict[str, dict[str, float]]:
        statistics: dict[str, dict[str, float]] = {}

        for bucket_name in self.total_counts:
            bucket_listings = [
                listing
                for listing in self.all_listings
                if self.get_bucket_name(listing.area) == bucket_name
            ]

            if not bucket_listings:
                statistics[bucket_name] = {
                    "average_price": 0,
                    "median_price": 0,
                    "average_price_per_m2": 0,
                    "median_price_per_m2": 0,
                }
                continue

            prices = [
                listing.estimated_price
                for listing in bucket_listings
            ]

            prices_per_m2 = [
                listing.price_per_m2
                for listing in bucket_listings
            ]

            statistics[bucket_name] = {
                "average_price": mean(prices),
                "median_price": median(prices),
                "average_price_per_m2": mean(prices_per_m2),
                "median_price_per_m2": median(prices_per_m2),
            }

        return statistics

    def create_interface(self) -> None:
        title = tk.Label(
            self.root,
            text="OLX Apartment Counter",
            font=("Segoe UI", 18, "bold"),
        )
        title.pack(pady=(20, 5))

        instructions = tk.Label(
            self.root,
            text="Copy an OLX results page, then click Analyse Clipboard.",
            font=("Segoe UI", 10),
        )
        instructions.pack(pady=(0, 15))

        self.status_label = tk.Label(
            self.root,
            text="No pages scanned yet.",
            font=("Segoe UI", 10),
        )
        self.status_label.pack(pady=(0, 10))

        self.results_frame = tk.Frame(self.root)
        self.results_frame.pack(fill="x", padx=60, pady=10)

        self.result_labels: dict[str, tk.Label] = {}

        for row_number, bucket_name in enumerate(self.total_counts):
            name_label = tk.Label(
                self.results_frame,
                text=bucket_name,
                font=("Segoe UI", 11),
                anchor="w",
            )
            name_label.grid(
                row=row_number,
                column=0,
                sticky="w",
                pady=5,
            )

            count_label = tk.Label(
                self.results_frame,
                text="0 (0.0%)",
                font=("Segoe UI", 11, "bold"),
                width=16,
                anchor="e",
            )
            count_label.grid(
                row=row_number,
                column=1,
                sticky="e",
                pady=5,
            )

            self.result_labels[bucket_name] = count_label

        self.total_label = tk.Label(
            self.root,
            text="Total apartments: 0",
            font=("Segoe UI", 12, "bold"),
        )
        self.total_label.pack(pady=15)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        analyse_button = tk.Button(
            button_frame,
            text="Analyse Clipboard",
            command=self.analyse_clipboard,
            width=18,
            height=2,
        )
        analyse_button.grid(row=0, column=0, padx=5)

        undo_button = tk.Button(
            button_frame,
            text="Undo Last Scan",
            command=self.undo_last_scan,
            width=15,
            height=2,
        )
        undo_button.grid(row=0, column=1, padx=5)

        export_button = tk.Button(
            button_frame,
            text="Export CSV",
            command=self.export_csv,
            width=12,
            height=2,
        )
        export_button.grid(row=0, column=2, padx=5)

        reset_button = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_results,
            width=10,
            height=2,
        )
        reset_button.grid(row=0, column=3, padx=5)

    def analyse_clipboard(self) -> None:
        try:
            text = self.root.clipboard_get()
        except tk.TclError:
            messagebox.showerror(
                "Clipboard error",
                "The clipboard does not contain readable text.",
            )
            return

        normalised_text = "\n".join(
            line.strip()
            for line in text.splitlines()
            if line.strip()
        )

        page_hash = hashlib.sha256(
            normalised_text.encode("utf-8")
        ).hexdigest()

        if page_hash in self.scanned_page_hashes:
            scan_again = messagebox.askyesno(
                "Duplicate page detected",
                (
                    "This page appears to have already been scanned.\n\n"
                    "Scan it again anyway?"
                ),
            )

            if not scan_again:
                return

        listings = extract_listings(text)
        areas = [listing.area for listing in listings]

        if not areas:
            messagebox.showwarning(
                "Nothing detected",
                "No apartment areas using the m² format were found.",
            )
            return

        page_counts = count_area_buckets(
            areas,
            self.bucket_limits,
        )

        # Remember the actual listings from this page.
        self.scan_history.append({
            "listings": listings.copy(),
            "page_hash": page_hash,
        })
        self.all_listings.extend(listings)

        for bucket_name, count in page_counts.items():
            self.total_counts[bucket_name] += count

        self.pages_scanned += 1

        self.status_label.config(
            text=f"Pages scanned: {self.pages_scanned} | Last page: {len(areas)} apartments"
        )

        self.scanned_page_hashes.add(page_hash)

        self.update_results()
        

    def update_results(self) -> None:
        total = sum(self.total_counts.values())

        for bucket_name, count in self.total_counts.items():
            percentage = count / total * 100 if total else 0

            self.result_labels[bucket_name].config(
                text=f"{count} ({percentage:.1f}%)"
            )

        self.total_label.config(
            text=f"Total apartments: {total}"
        )

    def undo_last_scan(self, event=None) -> None:
        if not self.scan_history:
            messagebox.showinfo(
                "Nothing to undo",
                "There are no scans to undo.",
            )
            return

        last_scan = self.scan_history.pop()
        last_listings = last_scan["listings"]
        last_page_hash = last_scan["page_hash"]

        self.scanned_page_hashes.discard(last_page_hash)
        last_areas = [listing.area for listing in last_listings]
        last_counts = count_area_buckets(
            last_areas,
            self.bucket_limits,
        )

        for bucket_name, count in last_counts.items():
            self.total_counts[bucket_name] -= count

        # Remove the same number of listings from the end.
        del self.all_listings[-len(last_listings):]

        self.pages_scanned -= 1
        undone_total = len(last_listings)

        if self.pages_scanned == 0:
            self.status_label.config(
                text=(
                    f"Last scan undone: {undone_total} apartments removed. "
                    "No pages remaining."
                )
            )
        else:
            self.status_label.config(
                text=(
                    f"Pages scanned: {self.pages_scanned} | "
                    f"Last scan undone: {undone_total} apartments removed"
                )
            )

        self.update_results()

    def export_csv(self) -> None:
        total = sum(self.total_counts.values())

        if total == 0:
            messagebox.showwarning(
                "Nothing to export",
                "There are no results to export yet.",
            )
            return

        folder_path = filedialog.askdirectory(
            title="Choose export folder",
        )

        if not folder_path:
            return

        export_folder = Path(folder_path)

        listings_path = export_folder / "olx_apartment_listings.csv"
        summary_path = export_folder / "olx_apartment_summary.csv"

        try:
            bucket_statistics = self.calculate_bucket_statistics()

            # Detailed listings file
            with open(
                listings_path,
                mode="w",
                newline="",
                encoding="utf-8-sig",
            ) as listings_file:
                writer = csv.writer(listings_file)

                writer.writerow([
                    "Area (m²)",
                    "Price per m² (zł)",
                    "Calculated total price (zł)",
                    "Area range",
                ])

                for listing in self.all_listings:
                    writer.writerow([
                        listing.area,
                        round(listing.price_per_m2, 2),
                        listing.estimated_price,
                        self.get_bucket_name(listing.area),
                    ])

            # Summary file
            with open(
                summary_path,
                mode="w",
                newline="",
                encoding="utf-8-sig",
            ) as summary_file:
                writer = csv.writer(summary_file)

                writer.writerow([
                    "Area range",
                    "Number of apartments",
                    "Share",
                    "Average price (zł)",
                    "Median price (zł)",
                    "Average price/m² (zł)",
                    "Median price/m² (zł)",
                ])

                for bucket_name, count in self.total_counts.items():
                    share = count / total if total else 0
                    stats = bucket_statistics[bucket_name]

                    writer.writerow([
                        bucket_name,
                        count,
                        round(share, 4),
                        round(stats["average_price"]),
                        round(stats["median_price"]),
                        round(stats["average_price_per_m2"], 2),
                        round(stats["median_price_per_m2"], 2),
                    ])

        except OSError as error:
            messagebox.showerror(
                "Export failed",
                f"The CSV files could not be saved.\n\n{error}",
            )
            return

        messagebox.showinfo(
            "Export complete",
            (
                "Two CSV files were saved:\n\n"
                "olx_apartment_listings.csv\n"
                "olx_apartment_summary.csv"
            ),
        )

    def reset_results(self) -> None:
        confirmed = messagebox.askyesno(
            "Reset results",
            "Reset all collected results?",
        )

        if not confirmed:
            return

        for bucket_name in self.total_counts:
            self.total_counts[bucket_name] = 0

        self.pages_scanned = 0
        self.scan_history.clear()
        self.all_listings.clear()
        self.scanned_page_hashes.clear()
        self.status_label.config(text="No pages scanned yet.")
        self.update_results()


def main() -> None:
    root = tk.Tk()
    ApartmentCounterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()