"""Capture sequential PNG screenshots while scrolling the window under the pointer."""

from datetime import datetime
import os
from pathlib import Path
import sys
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


def capture_series(mouse, grab, folder, count, clicks, settle_ms, schedule, finish):
    """Capture the first frame immediately, then alternate scrolls and frames."""
    saved = 0

    def capture():
        nonlocal saved
        try:
            mouse.failSafeCheck()
            with grab() as image:
                image.save(folder / f"capture_{saved + 1:03d}.png")
            saved += 1
            if saved < count:
                mouse.scroll(clicks)
                schedule(settle_ms, capture)
            else:
                finish(saved, "")
        except mouse.FailSafeException:
            finish(saved, "Stopped by moving the pointer to a screen corner.")
        except Exception as error:
            finish(saved, str(error))

    capture()


def main():
    root = tk.Tk()
    root.title("Scroll Screenshot")
    root.columnconfigure(0, weight=1)

    if sys.platform.startswith("linux") and (
        os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland"
        or not os.environ.get("DISPLAY")
    ):
        root.withdraw()
        messagebox.showerror(
            "X11 session required",
            "Log into an X11/Xorg session to use automatic scrolling on Linux.",
            parent=root,
        )
        root.destroy()
        return

    panel = ttk.Frame(root, padding=16)
    panel.grid(sticky="nsew")
    panel.columnconfigure(1, weight=1)

    direction = tk.StringVar(value="Down")
    count = tk.StringVar(value="5")
    clicks = tk.StringVar(value="6")
    delay = tk.StringVar(value="5")
    settle = tk.StringVar(value="1")
    output = tk.StringVar(value=str(Path.home() / "Scroll_Screenshots"))

    ttk.Label(panel, text="Scroll direction").grid(row=0, column=0, sticky="w")
    ttk.Combobox(
        panel, textvariable=direction, values=("Down", "Up"), state="readonly"
    ).grid(row=0, column=1, sticky="ew", pady=3)

    fields = (
        ("Number of screenshots", count, 1, 999, 1),
        ("Wheel clicks per scroll", clicks, 1, 100, 1),
        ("Start delay (seconds)", delay, 3, 60, 1),
        ("Pause after scrolling (seconds)", settle, 0.2, 30, 0.1),
    )
    for row, (label, value, low, high, step) in enumerate(fields, start=1):
        ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12))
        ttk.Spinbox(
            panel, from_=low, to=high, increment=step, textvariable=value,
        ).grid(row=row, column=1, sticky="ew", pady=3)

    def browse():
        selected = filedialog.askdirectory(parent=root)
        if selected:
            output.set(selected)

    ttk.Label(panel, text="Save to").grid(row=5, column=0, sticky="w")
    ttk.Entry(panel, textvariable=output, width=36).grid(row=5, column=1, sticky="ew")
    ttk.Button(panel, text="Browse…", command=browse).grid(row=5, column=2, padx=(8, 0))
    ttk.Label(
        panel,
        text="After Start, focus the target window and leave the pointer over its "
             "scrollable area. Move the pointer to a screen corner to stop.",
        wraplength=455,
    ).grid(row=6, column=0, columnspan=3, sticky="w", pady=12)
    status = tk.StringVar(value="Ready")
    ttk.Label(panel, textvariable=status, wraplength=455).grid(
        row=8, column=0, columnspan=3, sticky="w", pady=(10, 0)
    )

    def start():
        try:
            frames = int(count.get())
            distance = int(clicks.get())
            start_seconds = int(delay.get())
            pause = float(settle.get())
            if not (
                1 <= frames <= 999 and 1 <= distance <= 100
                and 3 <= start_seconds <= 60 and 0.2 <= pause <= 30
            ):
                raise ValueError("Check the screenshot count, scroll amount, and delays.")
            if not output.get().strip():
                raise ValueError("Choose an output folder.")

            import pyautogui
            from PIL import ImageGrab

            parent = Path(output.get().strip()).expanduser().resolve()
            parent.mkdir(parents=True, exist_ok=True)
            prefix = datetime.now().strftime("capture_%Y-%m-%d_%H-%M-%S_")
            folder = Path(tempfile.mkdtemp(prefix=prefix, dir=parent))
        except ImportError:
            messagebox.showerror(
                "Missing dependency",
                "Install the dependencies with Python's pip: pyautogui and Pillow.",
                parent=root,
            )
            return
        except Exception as error:
            messagebox.showerror("Unable to start", str(error), parent=root)
            return

        def finish(saved, detail):
            status.set(f"Saved {saved} PNG file(s) in {folder}" + (f"\n{detail}" if detail else ""))
            root.deiconify()

        signed_clicks = distance if direction.get() == "Up" else -distance
        root.withdraw()
        root.after(
            start_seconds * 1000,
            lambda: capture_series(
                pyautogui, ImageGrab.grab, folder, frames, signed_clicks,
                round(pause * 1000), root.after, finish,
            ),
        )

    ttk.Button(panel, text="Start capture", command=start).grid(
        row=7, column=0, columnspan=3, sticky="w"
    )
    root.mainloop()


if __name__ == "__main__":
    main()
