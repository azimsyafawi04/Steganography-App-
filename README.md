# Steganography-App-

A modern desktop application built with Python and CustomTkinter for hiding secret messages inside Image and Audio files using LSB (Least Significant Bit) steganography. It features secure AES-256 encryption and provides statistical and visual analysis tools.

## ✨ Features
* **Modern GUI:** Sleek dark-themed interface built with `customtkinter`.
* **Strong Encryption:** Uses AES-256 CBC with PBKDF2 key derivation for securing the secret message before hiding it.
* **Image & Audio Steganography:** Hide your data in lossless images (`.png`, `.bmp`) and audio files (`.wav`).
* **Visual Analysis:** Embedded Matplotlib charts comparing Cover vs Stego files (Histograms for images, Spectrograms for audio).
* **Statistical Anomaly Detection:** Calculates Chi-Square p-values to check if the LSB steganography is statistically detectable.

## 🚀 Setup & Installation

Make sure you have Python installed, then install the required dependencies:

```bash
pip install customtkinter Pillow numpy scipy matplotlib cryptography
```

## 💻 How to Run

Navigate to the project folder and run the `main_gui.py` script:

```bash
python main_gui.py
```

## 📖 How to Use

### Encode (Hide a message)
1. Open the **Encode** tab from the sidebar.
2. Click the dashed dropzone to select your cover file (`.png`, `.bmp`, or `.wav`).
3. Type your secret message into the text box, or load a `.txt` file.
4. Enter and confirm a strong password.
5. Click **Encode & Save** to choose where to save your new stego file.
6. The app will encrypt your message, hide it, and automatically generate an **Analysis Report** with charts.

### Decode (Retrieve a message)
1. Open the **Decode** tab.
2. Click the dropzone to select the stego file containing the hidden data.
3. Enter the exact password used during encoding.
4. Click **Decode**.
5. Your secret message will appear in the text box. You can then save it as a `.txt` file.

### Analyse
After successfully encoding a file, head to the **Analyse** tab to view side-by-side file sizes, Chi-Square anomaly detection scores, and embedded visual charts representing the changes made to the file.
