import os
import wave
import numpy as np
from PIL import Image
from scipy.stats import chisquare
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

# Set dark theme for matplotlib globally
plt.style.use('dark_background')

def calculate_chi_square(stego_path, file_type):
    if file_type == 'image':
        arr = np.array(Image.open(stego_path)).flatten()
    elif file_type == 'audio':
        with wave.open(stego_path, 'rb') as wf:
            arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
            
    lsb_bits = arr & 1
    counts = np.bincount(lsb_bits, minlength=2)
    total = counts.sum()
    if total == 0:
        return 0.0, 1.0
        
    expected = np.array([total / 2.0, total / 2.0])
    with np.errstate(divide='ignore', invalid='ignore'):
        chi_stat, p_val = chisquare(f_obs=counts, f_exp=expected)
        
    return chi_stat, p_val

def compare_file_size(cover_path, stego_path):
    c_size = os.path.getsize(cover_path) / 1024.0
    s_size = os.path.getsize(stego_path) / 1024.0
    return c_size, s_size

def plot_histogram(cover_path, stego_path):
    cover_arr = np.array(Image.open(cover_path)).flatten()
    stego_arr = np.array(Image.open(stego_path)).flatten()
    
    fig = Figure(figsize=(8, 4), facecolor='#1a1a2e')
    ax1 = fig.add_subplot(121)
    ax1.hist(cover_arr, bins=256, range=(0, 255), color='#7f5af0', alpha=0.8)
    ax1.set_title('Cover Image', color='white')
    ax1.tick_params(colors='white')
    ax1.set_facecolor('#0f0f0f')
    
    ax2 = fig.add_subplot(122)
    ax2.hist(stego_arr, bins=256, range=(0, 255), color='#2cb67d', alpha=0.8)
    ax2.set_title('Stego Image', color='white')
    ax2.tick_params(colors='white')
    ax2.set_facecolor('#0f0f0f')
    
    fig.tight_layout()
    return fig

def plot_spectrogram(cover_path, stego_path):
    with wave.open(cover_path, 'rb') as wf:
        sr = wf.getframerate()
        cover_sig = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
    with wave.open(stego_path, 'rb') as wf:
        stego_sig = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
        
    fig = Figure(figsize=(8, 4), facecolor='#1a1a2e')
    
    ax1 = fig.add_subplot(121)
    ax1.specgram(cover_sig.astype(np.float32), NFFT=1024, Fs=sr, noverlap=512, cmap='viridis')
    ax1.set_title('Cover Audio', color='white')
    ax1.tick_params(colors='white')
    ax1.set_facecolor('#0f0f0f')
    
    ax2 = fig.add_subplot(122)
    ax2.specgram(stego_sig.astype(np.float32), NFFT=1024, Fs=sr, noverlap=512, cmap='viridis')
    ax2.set_title('Stego Audio', color='white')
    ax2.tick_params(colors='white')
    ax2.set_facecolor('#0f0f0f')
    
    fig.tight_layout()
    return fig
