import wave
import numpy as np
from PIL import Image
from core_crypto import END_MARKER

def bytes_to_bits(data: bytes) -> np.ndarray:
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8))

def bits_to_bytes(bits: np.ndarray) -> bytes:
    return np.packbits(bits).tobytes()

def embed_lsb(cover_array: np.ndarray, secret_bytes: bytes) -> np.ndarray:
    bits = bytes_to_bits(secret_bytes)
    if bits.size > cover_array.size:
        raise ValueError(f"Payload too large! Max capacity: {cover_array.size // 8} bytes. Needed: {len(secret_bytes)} bytes.")
    
    stego = cover_array.copy()
    mask = ~np.array([1], dtype=stego.dtype)[0]
    stego[:bits.size] = (stego[:bits.size] & mask) | bits.astype(stego.dtype)
    return stego

def extract_lsb(stego_array: np.ndarray) -> bytes:
    extracted_bits = stego_array & 1
    extracted_bytes = bits_to_bytes(extracted_bits)
    
    end_idx = extracted_bytes.find(END_MARKER)
    if end_idx == -1:
        raise ValueError("End marker not found. The file might not contain a hidden message.")
    return extracted_bytes[:end_idx]

def encode_image(cover_path, secret_bytes, output_path):
    img = Image.open(cover_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    img_array = np.array(img).flatten()
    stego_array = embed_lsb(img_array, secret_bytes)
    
    stego_img = stego_array.reshape(img.size[1], img.size[0], 3)
    Image.fromarray(stego_img.astype(np.uint8)).save(output_path, format="PNG")

def decode_image(stego_path):
    img = Image.open(stego_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    img_array = np.array(img).flatten()
    return extract_lsb(img_array)

def encode_audio(cover_path, secret_bytes, output_path):
    with wave.open(cover_path, 'rb') as wf:
        n_channels = wf.getnchannels()
        samp_width = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        frames = wf.readframes(n_frames)
    
    if samp_width == 1:
        dtype = np.uint8
    elif samp_width == 2:
        dtype = np.int16
    elif samp_width == 4:
        dtype = np.int32
    else:
        raise ValueError(f"Unsupported audio sample width: {samp_width}")
        
    audio_array = np.frombuffer(frames, dtype=dtype)
    stego_array = embed_lsb(audio_array, secret_bytes)
    
    with wave.open(output_path, 'wb') as wf:
        wf.setnchannels(n_channels)
        wf.setsampwidth(samp_width)
        wf.setframerate(framerate)
        wf.writeframes(stego_array.tobytes())

def decode_audio(stego_path):
    with wave.open(stego_path, 'rb') as wf:
        samp_width = wf.getsampwidth()
        frames = wf.readframes(wf.getnframes())
        
    if samp_width == 1:
        dtype = np.uint8
    elif samp_width == 2:
        dtype = np.int16
    elif samp_width == 4:
        dtype = np.int32
    else:
        raise ValueError(f"Unsupported audio sample width: {samp_width}")
        
    audio_array = np.frombuffer(frames, dtype=dtype)
    return extract_lsb(audio_array)
