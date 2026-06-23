import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding

END_MARKER = b'\x00\xFF\x00\xFF'

def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    return kdf.derive(password.encode('utf-8'))

def encrypt_message(msg: bytes, password: str) -> bytes:
    salt = os.urandom(16)
    iv = os.urandom(16)
    key = derive_key(password, salt)
    
    padder = padding.PKCS7(128).padder()
    padded_msg = padder.update(msg) + padder.finalize()
    
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_msg) + encryptor.finalize()
    
    return salt + iv + ciphertext + END_MARKER

def decrypt_message(payload: bytes, password: str) -> bytes:
    if len(payload) < 32:
        raise ValueError("Payload too short.")
    salt = payload[:16]
    iv = payload[16:32]
    ciphertext = payload[32:]
    
    key = derive_key(password, salt)
    
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    
    try:
        padded_msg = decryptor.update(ciphertext) + decryptor.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        msg = unpadder.update(padded_msg) + unpadder.finalize()
        return msg
    except ValueError:
        raise ValueError("Invalid password or corrupted data.")
