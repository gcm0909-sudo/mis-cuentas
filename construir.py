"""Genera la página. Uso: construir.py datos.json salida.html [archivo_con_clave]
Con clave, los datos quedan cifrados (AES-256-GCM) dentro de la página.
Todo gasto e ingreso lleva "id" unico (ingresos: sueldo-AAAA-MM, quincena-AAAA-MM). Un respaldo de la pagina trae {gastos, ingresos, borrados}: fusionar por id.
gasto: {"id","fecha","periodo","quien":"yo|esposa","concepto","categoria","monto","tipo":"gasto|pago_tarjeta","fijo":"id de fijos, opcional"}
pago_tarjeta: baja el saldo, no suma al total gastado."""
import sys, json, os, base64
d = json.load(open(sys.argv[1], encoding="utf-8"))
for l in d["liquidaciones"]:
    h = sum(x[1] for x in l["haberes"]); s = sum(x[1] for g in l["descuentos"].values() for x in g)
    assert h - s == l["liquido"], (l["mes"], h, s, l["liquido"])
for g in d["gastos"]:
    assert g["quien"] in ("yo", "esposa") and g.get("tipo", "gasto") in ("gasto", "pago_tarjeta") and isinstance(g["monto"], int), g
    assert g["fecha"] and g["periodo"] and g["concepto"] and g["categoria"], g
ids = [x["id"] for x in d["gastos"] + d["ingresos"]]; assert len(ids) == len(set(ids))
out = d
if len(sys.argv) > 3:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    k = open(sys.argv[3], encoding="utf-8").read().strip().encode(); s, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, s, 600000).derive(k)
    b = lambda x: base64.b64encode(x).decode()
    out = {"cifrado": b(AESGCM(key).encrypt(iv, json.dumps(d).encode(), None)), "s": b(s), "iv": b(iv)}
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plantilla.html"), encoding="utf-8").read()
open(sys.argv[2], "w", encoding="utf-8").write(t.replace("/*DATOS*/null", json.dumps(out, ensure_ascii=False).replace("<", "\\u003c")))
