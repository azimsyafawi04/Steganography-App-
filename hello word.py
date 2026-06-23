#!/usr/bin/env python3
"""
IKB21303 – Data Hiding & Encryption (Assignment 2)
Image Steganography Tool – Hide & Extract arbitrary files inside images
"""

from __future__ import annotations   # 🔹 betulkan (bukan _future_)

import argparse
import os
import struct
import sys
from dataclasses import dataclass
from typing import Tuple, Optional

import numpy as np
from PIL import Image

# Matplotlib is only imported when used (for headless safety)

MAGIC = b"STG1"

@dataclass
class EmbedReport:
    cover_path: str
    secret_path: str
    output_path: str
    cover_size_bytes: int
    stego_size_bytes: int
    capacity_bytes: int
    payload_bytes: int

# (semua function lain kekal sama)

# --------- GUI ---------
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    class App(tk.Tk):
        def __init__(self):   # 🔹 betulkan (bukan _init_)
            super().__init__()
            self.title("IKB21303 – Image Steganography Tool (LSB)")
            self.geometry("820x520")

            self.cover_path = tk.StringVar()
            self.secret_path = tk.StringVar()
            self.output_path = tk.StringVar(value="stego.png")
            self.stego_path = tk.StringVar()
            self.extract_outdir = tk.StringVar(value="extracted")

            nb = ttk.Notebook(self)
            nb.pack(fill=tk.BOTH, expand=True)

            self.embed_frame = ttk.Frame(nb)
            self.extract_frame = ttk.Frame(nb)
            self.analyze_frame = ttk.Frame(nb)

            nb.add(self.embed_frame, text="Embed (Hide File)")
            nb.add(self.extract_frame, text="Extract (Reveal File)")
            nb.add(self.analyze_frame, text="Analyze (Histogram & Sizes)")

            self._build_embed()
            self._build_extract()
            self._build_analyze()

        # (yang lain sama macam code asal)

    App().mainloop()

# --------- MAIN ---------
if __name__ == "__main__":   # 🔹 betulkan (bukan _name_)
    raise SystemExit(main())
