"""Recupera los datos de una página cifrada. Uso: abrir.py index.html archivo_con_clave datos.json
No subir nunca datos.json ni la clave al repositorio."""
import sys, re, json, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
o = json.loads(re.search(r'const D0=(\{.*?\}),LS=', open(sys.argv[1], encoding="utf-8").read()).group(1))
b = base64.b64decode
key = PBKDF2HMAC(hashes.SHA256(), 32, b(o["s"]), 600000).derive(open(sys.argv[2]).read().strip().encode())
json.dump(json.loads(AESGCM(key).decrypt(b(o["iv"]), b(o["cifrado"]), None)), open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
