"""Tkinter desktop app: auto-detect networks, or type one in by hand."""
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import ImageTk

from . import core, windows


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wi-Fi QR Code Maker")
        self.minsize(820, 500)
        self.networks = []
        self._photo = None
        self._image = None

        self.ssid = tk.StringVar()
        self.password = tk.StringVar()
        self.security = tk.StringVar(value="WPA")
        self.hidden = tk.BooleanVar()
        self.show_pw = tk.BooleanVar()
        self.status = tk.StringVar(value="Looking for your networks...")

        self._build()
        for var in (self.ssid, self.password, self.security, self.hidden):
            var.trace_add("write", lambda *_: self.render())
        self.refresh()

    # ---- layout -------------------------------------------------------------
    def _build(self):
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        left = ttk.Frame(root)
        left.grid(row=0, column=0, sticky="ns", padx=(0, 16))
        ttk.Label(left, text="Detected networks", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.listbox = tk.Listbox(left, width=28, height=10, exportselection=False)
        self.listbox.pack(fill="y", expand=True, pady=6)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        ttk.Button(left, text="Refresh", command=self.refresh).pack(fill="x")
        ttk.Button(left, text="Save all as PNG...", command=self.save_all).pack(fill="x", pady=(6, 0))

        form = ttk.Frame(root)
        form.grid(row=0, column=1, sticky="nsew")
        form.columnconfigure(0, weight=1)
        ttk.Label(form, text="Network name").grid(sticky="w")
        ttk.Entry(form, textvariable=self.ssid).grid(sticky="ew", pady=(2, 10))
        ttk.Label(form, text="Password").grid(sticky="w")
        self.pw_entry = ttk.Entry(form, textvariable=self.password, show="*")
        self.pw_entry.grid(sticky="ew", pady=(2, 4))
        ttk.Checkbutton(form, text="Show password", variable=self.show_pw,
                        command=lambda: self.pw_entry.config(show="" if self.show_pw.get() else "*")).grid(sticky="w")
        ttk.Label(form, text="Security").grid(sticky="w", pady=(10, 0))
        ttk.Combobox(form, textvariable=self.security, values=core.SECURITY_TYPES,
                     state="readonly").grid(sticky="w", pady=2)
        ttk.Checkbutton(form, text="Hidden network", variable=self.hidden).grid(sticky="w", pady=(8, 0))
        ttk.Label(form, textvariable=self.status, foreground="#666", wraplength=300,
                  justify="left").grid(sticky="w", pady=(16, 0))

        right = ttk.Frame(root)
        right.grid(row=0, column=2, sticky="n", padx=(16, 0))
        self.qr_label = ttk.Label(right, anchor="center", justify="center")
        self.qr_label.pack()
        ttk.Button(right, text="Save PNG...", command=self.save_one).pack(pady=10)

    # ---- actions ------------------------------------------------------------
    def refresh(self):
        self.status.set("Looking for your networks...")

        def work():
            nets = windows.detect_all() if windows.is_windows() else []
            self.after(0, lambda: self.show_networks(nets))

        threading.Thread(target=work, daemon=True).start()

    def show_networks(self, nets):
        self.networks = nets
        self.listbox.delete(0, "end")
        for n in nets:
            self.listbox.insert("end", ("\U0001F4F6 " if n.source == "hotspot" else "") + n.ssid)
        if nets:
            self.status.set(f"Found {len(nets)} network(s). Pick one, or type your own.")
            self.listbox.selection_set(0)
            self.on_select()
        else:
            self.status.set("No networks detected. Type the details in by hand.")
            self.render()

    def on_select(self, _event=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        n = self.networks[sel[0]]
        self.ssid.set(n.ssid)
        self.password.set(n.password)
        self.security.set(n.security)
        self.hidden.set(n.hidden)

    def current(self):
        return core.Network(self.ssid.get(), self.password.get(), self.security.get(), self.hidden.get())

    def render(self):
        if not self.ssid.get():
            self._image = None
            self.qr_label.config(image="", text="Enter a network name\nto see the QR code")
            return
        self._image = core.network_qr(self.current(), box_size=8)
        self._photo = ImageTk.PhotoImage(self._image.convert("RGB"))
        self.qr_label.config(image=self._photo, text="")

    def save_one(self):
        if not self._image:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image", "*.png")],
                                            initialfile=core.safe_filename(self.ssid.get()) + ".png")
        if path:
            core.network_qr(self.current()).save(path)

    def save_all(self):
        if not self.networks:
            messagebox.showinfo("Nothing to save", "No networks were detected.")
            return
        folder = filedialog.askdirectory(title="Choose a folder for the QR codes")
        if not folder:
            return
        for n in self.networks:
            core.network_qr(n).save(f"{folder}/{core.safe_filename(n.ssid)}.png")
        messagebox.showinfo("Done", f"Saved {len(self.networks)} QR code(s). They contain your passwords, so keep the folder private.")


def main():
    App().mainloop()
