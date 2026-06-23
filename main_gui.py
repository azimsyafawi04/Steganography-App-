import os
import threading
import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import our backend modules
from core_crypto import encrypt_message, decrypt_message
from core_lsb import encode_image, decode_image, encode_audio, decode_audio
from core_analysis import calculate_chi_square, compare_file_size, plot_histogram, plot_spectrogram

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG_COLOR = "#0f0f0f"
SIDEBAR_COLOR = "#1a1a2e"
ACCENT_COLOR = "#7f5af0"
ACCENT_HOVER = "#6b47dc"
SECONDARY_COLOR = "#2cb67d"
SECONDARY_HOVER = "#249666"

class StegoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Steganography App")
        self.geometry("1000x700")
        self.minsize(900, 600)
        self.configure(fg_color=BG_COLOR)
        
        # Grid layout: 1 row, 2 columns (sidebar, main)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Current state
        self.enc_cover_path = None
        self.enc_stego_path = None
        self.dec_stego_path = None
        self.last_analysis_fig = None
        self.last_file_type = None
        
        self.setup_sidebar()
        self.setup_encode_panel()
        self.setup_decode_panel()
        self.setup_analyse_panel()
        
        self.select_frame("encode")
        
    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=SIDEBAR_COLOR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Stego Tool", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))
        
        self.btn_encode = ctk.CTkButton(self.sidebar, text="🔒 Encode", fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("encode"))
        self.btn_encode.grid(row=1, column=0, padx=20, pady=10)
        
        self.btn_decode = ctk.CTkButton(self.sidebar, text="🔓 Decode", fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("decode"))
        self.btn_decode.grid(row=2, column=0, padx=20, pady=10)
        
        self.btn_analyse = ctk.CTkButton(self.sidebar, text="📊 Analyse", fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("analyse"))
        self.btn_analyse.grid(row=3, column=0, padx=20, pady=10)
        
        self.version_label = ctk.CTkLabel(self.sidebar, text="v2.0.0", font=ctk.CTkFont(size=10), text_color="gray50")
        self.version_label.grid(row=6, column=0, padx=20, pady=20)
        
    def select_frame(self, name):
        # Update button colors
        self.btn_encode.configure(fg_color=ACCENT_COLOR if name == "encode" else "transparent")
        self.btn_decode.configure(fg_color=ACCENT_COLOR if name == "decode" else "transparent")
        self.btn_analyse.configure(fg_color=ACCENT_COLOR if name == "analyse" else "transparent")
        
        # Show selected frame
        if name == "encode":
            self.encode_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        else:
            self.encode_frame.grid_forget()
            
        if name == "decode":
            self.decode_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        else:
            self.decode_frame.grid_forget()
            
        if name == "analyse":
            self.analyse_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.refresh_analyse_panel()
        else:
            self.analyse_frame.grid_forget()

    # ---- ENCODE PANEL ----
    def setup_encode_panel(self):
        self.encode_frame = ctk.CTkFrame(self, fg_color=SIDEBAR_COLOR, corner_radius=12)
        self.encode_frame.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(self.encode_frame, text="Encode Secret Message", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Step 1: Upload cover
        lbl1 = ctk.CTkLabel(self.encode_frame, text="1. Select Cover File (.png, .bmp, .wav)", font=ctk.CTkFont(weight="bold"))
        lbl1.grid(row=1, column=0, padx=20, pady=(10,0), sticky="w")
        
        self.enc_dropzone = ctk.CTkButton(self.encode_frame, text="Click to browse files...", fg_color="transparent", 
                                          border_width=2, border_color=ACCENT_COLOR, hover_color="#2a2a3e",
                                          height=60, command=self.browse_enc_cover)
        self.enc_dropzone.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        # Step 2: Secret Message
        lbl2 = ctk.CTkLabel(self.encode_frame, text="2. Secret Message", font=ctk.CTkFont(weight="bold"))
        lbl2.grid(row=3, column=0, padx=20, pady=(10,0), sticky="w")
        
        self.enc_text = ctk.CTkTextbox(self.encode_frame, height=100, corner_radius=12)
        self.enc_text.grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        
        btn_load_txt = ctk.CTkButton(self.encode_frame, text="Load .txt File", fg_color="transparent", border_width=1, command=self.load_enc_txt)
        btn_load_txt.grid(row=5, column=0, padx=20, pady=0, sticky="w")
        
        # Step 3: Password
        lbl3 = ctk.CTkLabel(self.encode_frame, text="3. Secure Password", font=ctk.CTkFont(weight="bold"))
        lbl3.grid(row=6, column=0, padx=20, pady=(20,0), sticky="w")
        
        pass_frame = ctk.CTkFrame(self.encode_frame, fg_color="transparent")
        pass_frame.grid(row=7, column=0, padx=20, pady=10, sticky="ew")
        pass_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.enc_pass = ctk.CTkEntry(pass_frame, show="*", placeholder_text="Password", corner_radius=12)
        self.enc_pass.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        
        self.enc_pass_conf = ctk.CTkEntry(pass_frame, show="*", placeholder_text="Confirm Password", corner_radius=12)
        self.enc_pass_conf.grid(row=0, column=1, padx=(10, 0), sticky="ew")
        
        self.show_pass_btn = ctk.CTkButton(pass_frame, text="👁", width=30, fg_color="transparent", command=self.toggle_enc_password)
        self.show_pass_btn.grid(row=0, column=2, padx=10)
        
        # Action button & progress
        self.enc_progress = ctk.CTkProgressBar(self.encode_frame, progress_color=ACCENT_COLOR)
        self.enc_progress.set(0)
        
        self.btn_do_encode = ctk.CTkButton(self.encode_frame, text="Encode & Save", fg_color=ACCENT_COLOR, hover_color=ACCENT_HOVER, corner_radius=12, height=40, font=ctk.CTkFont(weight="bold"), command=self.start_encode)
        self.btn_do_encode.grid(row=9, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.lbl_enc_status = ctk.CTkLabel(self.encode_frame, text="")
        self.lbl_enc_status.grid(row=10, column=0, pady=5)
        
    def browse_enc_cover(self):
        path = filedialog.askopenfilename(filetypes=[("Image/Audio", "*.png;*.bmp;*.wav")])
        if path:
            self.enc_cover_path = path
            fname = os.path.basename(path)
            fsize = os.path.getsize(path) / 1024.0
            self.enc_dropzone.configure(text=f"{fname} ({fsize:.1f} KB)")
            
    def load_enc_txt(self):
        path = filedialog.askopenfilename(filetypes=[("Text File", "*.txt")])
        if path:
            with open(path, 'r', encoding='utf-8') as f:
                self.enc_text.delete("1.0", "end")
                self.enc_text.insert("end", f.read())
                
    def toggle_enc_password(self):
        current = self.enc_pass.cget("show")
        new_show = "" if current == "*" else "*"
        self.enc_pass.configure(show=new_show)
        self.enc_pass_conf.configure(show=new_show)

    def start_encode(self):
        if not self.enc_cover_path:
            self.show_enc_status("Error: Please select a cover file.", "red")
            return
        msg = self.enc_text.get("1.0", "end").strip()
        if not msg:
            self.show_enc_status("Error: Message is empty.", "red")
            return
        p1 = self.enc_pass.get()
        p2 = self.enc_pass_conf.get()
        if not p1 or p1 != p2:
            self.show_enc_status("Error: Passwords do not match or are empty.", "red")
            return
            
        ext = os.path.splitext(self.enc_cover_path)[1].lower()
        if ext in ['.png', '.bmp']:
            out_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")])
            ftype = 'image'
        elif ext == '.wav':
            out_path = filedialog.asksaveasfilename(defaultextension=".wav", filetypes=[("WAV Audio", "*.wav")])
            ftype = 'audio'
        else:
            self.show_enc_status("Error: Unsupported format.", "red")
            return
            
        if not out_path:
            return
            
        self.enc_stego_path = out_path
        self.last_file_type = ftype
        self.enc_progress.grid(row=8, column=0, padx=20, pady=10, sticky="ew")
        self.enc_progress.start()
        self.btn_do_encode.configure(state="disabled")
        
        threading.Thread(target=self.run_encode_thread, args=(msg, p1, out_path, ftype)).start()

    def run_encode_thread(self, msg, pwd, out_path, ftype):
        try:
            payload = encrypt_message(msg.encode('utf-8'), pwd)
            if ftype == 'image':
                encode_image(self.enc_cover_path, payload, out_path)
                fig = plot_histogram(self.enc_cover_path, out_path)
            else:
                encode_audio(self.enc_cover_path, payload, out_path)
                fig = plot_spectrogram(self.enc_cover_path, out_path)
                
            self.last_analysis_fig = fig
            self.after(0, lambda: self.finish_encode(True, "Successfully encoded! You can view the analysis now."))
        except Exception as e:
            self.after(0, lambda e=e: self.finish_encode(False, f"Error: {e}"))
            
    def finish_encode(self, success, msg):
        self.enc_progress.stop()
        self.enc_progress.grid_forget()
        self.btn_do_encode.configure(state="normal")
        self.show_enc_status(msg, SECONDARY_COLOR if success else "red")
        
    def show_enc_status(self, msg, color):
        self.lbl_enc_status.configure(text=msg, text_color=color)

    # ---- DECODE PANEL ----
    def setup_decode_panel(self):
        self.decode_frame = ctk.CTkFrame(self, fg_color=SIDEBAR_COLOR, corner_radius=12)
        self.decode_frame.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(self.decode_frame, text="Decode Secret Message", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        lbl1 = ctk.CTkLabel(self.decode_frame, text="1. Select Stego File (.png, .wav)", font=ctk.CTkFont(weight="bold"))
        lbl1.grid(row=1, column=0, padx=20, pady=(10,0), sticky="w")
        
        self.dec_dropzone = ctk.CTkButton(self.decode_frame, text="Click to browse files...", fg_color="transparent", 
                                          border_width=2, border_color=SECONDARY_COLOR, hover_color="#2a2a3e",
                                          height=60, command=self.browse_dec_stego)
        self.dec_dropzone.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        lbl2 = ctk.CTkLabel(self.decode_frame, text="2. Password", font=ctk.CTkFont(weight="bold"))
        lbl2.grid(row=3, column=0, padx=20, pady=(10,0), sticky="w")
        
        pass_frame = ctk.CTkFrame(self.decode_frame, fg_color="transparent")
        pass_frame.grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        pass_frame.grid_columnconfigure(0, weight=1)
        
        self.dec_pass = ctk.CTkEntry(pass_frame, show="*", placeholder_text="Password", corner_radius=12)
        self.dec_pass.grid(row=0, column=0, sticky="ew")
        
        self.show_dec_pass_btn = ctk.CTkButton(pass_frame, text="👁", width=30, fg_color="transparent", command=self.toggle_dec_password)
        self.show_dec_pass_btn.grid(row=0, column=1, padx=10)
        
        self.dec_progress = ctk.CTkProgressBar(self.decode_frame, progress_color=SECONDARY_COLOR)
        self.dec_progress.set(0)
        
        self.btn_do_decode = ctk.CTkButton(self.decode_frame, text="Decode", fg_color=SECONDARY_COLOR, hover_color=SECONDARY_HOVER, corner_radius=12, height=40, font=ctk.CTkFont(weight="bold"), command=self.start_decode)
        self.btn_do_decode.grid(row=6, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.lbl_dec_status = ctk.CTkLabel(self.decode_frame, text="")
        self.lbl_dec_status.grid(row=7, column=0, pady=5)
        
        lbl3 = ctk.CTkLabel(self.decode_frame, text="Decoded Message:", font=ctk.CTkFont(weight="bold"))
        lbl3.grid(row=8, column=0, padx=20, pady=(10,0), sticky="w")
        
        self.dec_text = ctk.CTkTextbox(self.decode_frame, height=150, corner_radius=12)
        self.dec_text.grid(row=9, column=0, padx=20, pady=10, sticky="ew")
        
        btn_save_txt = ctk.CTkButton(self.decode_frame, text="Save to .txt", fg_color="transparent", border_width=1, command=self.save_dec_txt)
        btn_save_txt.grid(row=10, column=0, padx=20, pady=0, sticky="w")
        
    def browse_dec_stego(self):
        path = filedialog.askopenfilename(filetypes=[("Image/Audio", "*.png;*.wav")])
        if path:
            self.dec_stego_path = path
            fname = os.path.basename(path)
            self.dec_dropzone.configure(text=fname)
            
    def toggle_dec_password(self):
        current = self.dec_pass.cget("show")
        new_show = "" if current == "*" else "*"
        self.dec_pass.configure(show=new_show)
        
    def start_decode(self):
        if not self.dec_stego_path:
            self.show_dec_status("Error: Please select a stego file.", "red")
            return
        pwd = self.dec_pass.get()
        if not pwd:
            self.show_dec_status("Error: Password is empty.", "red")
            return
            
        ext = os.path.splitext(self.dec_stego_path)[1].lower()
        if ext in ['.png', '.bmp']:
            ftype = 'image'
        elif ext == '.wav':
            ftype = 'audio'
        else:
            self.show_dec_status("Error: Unsupported format.", "red")
            return
            
        self.dec_progress.grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        self.dec_progress.start()
        self.btn_do_decode.configure(state="disabled")
        
        threading.Thread(target=self.run_decode_thread, args=(pwd, ftype)).start()
        
    def run_decode_thread(self, pwd, ftype):
        try:
            if ftype == 'image':
                payload = decode_image(self.dec_stego_path)
            else:
                payload = decode_audio(self.dec_stego_path)
                
            msg_bytes = decrypt_message(payload, pwd)
            self.after(0, lambda msg=msg_bytes.decode('utf-8'): self.finish_decode(True, "Decoded successfully!", msg))
        except Exception as e:
            self.after(0, lambda e=e: self.finish_decode(False, f"Error: {e}"))
            
    def finish_decode(self, success, status_msg, msg=""):
        self.dec_progress.stop()
        self.dec_progress.grid_forget()
        self.btn_do_decode.configure(state="normal")
        self.show_dec_status(status_msg, SECONDARY_COLOR if success else "red")
        if success:
            self.dec_text.delete("1.0", "end")
            self.dec_text.insert("end", msg)
            
    def show_dec_status(self, msg, color):
        self.lbl_dec_status.configure(text=msg, text_color=color)
        
    def save_dec_txt(self):
        msg = self.dec_text.get("1.0", "end").strip()
        if not msg:
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File", "*.txt")])
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(msg)
                
    # ---- ANALYSE PANEL ----
    def setup_analyse_panel(self):
        self.analyse_frame = ctk.CTkFrame(self, fg_color=BG_COLOR, corner_radius=12)
        self.analyse_frame.grid_columnconfigure(0, weight=1)
        self.analyse_frame.grid_rowconfigure(2, weight=1)
        
        title = ctk.CTkLabel(self.analyse_frame, text="Analysis Report", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Stats container
        self.stats_frame = ctk.CTkFrame(self.analyse_frame, fg_color="transparent")
        self.stats_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        self.lbl_csize = ctk.CTkLabel(self.stats_frame, text="Cover Size: N/A", fg_color=SIDEBAR_COLOR, corner_radius=8, padx=10, pady=10)
        self.lbl_csize.grid(row=0, column=0, padx=5, sticky="ew")
        
        self.lbl_ssize = ctk.CTkLabel(self.stats_frame, text="Stego Size: N/A", fg_color=SIDEBAR_COLOR, corner_radius=8, padx=10, pady=10)
        self.lbl_ssize.grid(row=0, column=1, padx=5, sticky="ew")
        
        self.lbl_chi = ctk.CTkLabel(self.stats_frame, text="Chi-Square p-value: N/A", fg_color=SIDEBAR_COLOR, corner_radius=8, padx=10, pady=10)
        self.lbl_chi.grid(row=0, column=2, padx=5, sticky="ew")
        
        # Canvas container
        self.canvas_frame = ctk.CTkFrame(self.analyse_frame, fg_color=SIDEBAR_COLOR, corner_radius=12)
        self.canvas_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        self.chart_canvas = None
        
    def refresh_analyse_panel(self):
        if not self.enc_cover_path or not self.enc_stego_path or not os.path.exists(self.enc_stego_path):
            for widget in self.canvas_frame.winfo_children():
                widget.destroy()
            ctk.CTkLabel(self.canvas_frame, text="No analysis available. Encode a file first.").pack(expand=True)
            return
            
        c_size, s_size = compare_file_size(self.enc_cover_path, self.enc_stego_path)
        chi_stat, p_val = calculate_chi_square(self.enc_stego_path, self.last_file_type)
        
        self.lbl_csize.configure(text=f"Cover Size:\n{c_size:.2f} KB")
        self.lbl_ssize.configure(text=f"Stego Size:\n{s_size:.2f} KB")
        self.lbl_chi.configure(text=f"Chi2: {chi_stat:.1f}\np-value: {p_val:.4f}")
        
        if self.last_analysis_fig:
            for widget in self.canvas_frame.winfo_children():
                widget.destroy()
            
            self.chart_canvas = FigureCanvasTkAgg(self.last_analysis_fig, master=self.canvas_frame)
            self.chart_canvas.draw()
            self.chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

if __name__ == "__main__":
    app = StegoApp()
    app.mainloop()
