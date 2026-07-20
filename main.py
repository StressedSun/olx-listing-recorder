import tkinter as tk
from tkinter import messagebox

from parser import extract_areas, count_area_buckets


class ApartmentCounterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("OLX Apartment Counter")
        self.root.geometry("520x520")
        self.root.resizable(False, False)

        self.total_counts = {
            "Up to 20 m²": 0,
            "20 – 40 m²": 0,
            "40 – 60 m²": 0,
            "60 – 80 m²": 0,
            "80 – 100 m²": 0,
            "Over 100 m²": 0,
        }

        self.pages_scanned = 0
        self.scan_history: list[dict[str, int]] = []

        self.create_interface()
        self.update_results()

        self.root.bind_all("<Control-z>", self.undo_last_scan)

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

        reset_button = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_results,
            width=10,
            height=2,
        )
        reset_button.grid(row=0, column=2, padx=5)

    def analyse_clipboard(self) -> None:
        try:
            text = self.root.clipboard_get()
        except tk.TclError:
            messagebox.showerror(
                "Clipboard error",
                "The clipboard does not contain readable text.",
            )
            return

        areas = extract_areas(text)

        if not areas:
            messagebox.showwarning(
                "Nothing detected",
                "No apartment areas using the m² format were found.",
            )
            return

        page_counts = count_area_buckets(areas)

        self.scan_history.append(page_counts.copy())

        for bucket_name, count in page_counts.items():
            self.total_counts[bucket_name] += count

        self.pages_scanned += 1

        self.status_label.config(
            text=f"Pages scanned: {self.pages_scanned} | Last page: {len(areas)} apartments"
        )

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

        for bucket_name, count in last_scan.items():
            self.total_counts[bucket_name] -= count

        self.pages_scanned -= 1

        undone_total = sum(last_scan.values())

        if self.pages_scanned == 0:
            self.status_label.config(
                text=f"Last scan undone: {undone_total} apartments removed. No pages remaining."
            )
        else:
            self.status_label.config(
                text=(
                    f"Pages scanned: {self.pages_scanned} | "
                    f"Last scan undone: {undone_total} apartments removed"
                )
            )

        self.update_results()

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
        self.status_label.config(text="No pages scanned yet.")
        self.update_results()


def main() -> None:
    root = tk.Tk()
    ApartmentCounterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()