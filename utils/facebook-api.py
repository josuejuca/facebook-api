#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import sys
import requests
from typing import Optional

# ============================
# EDITE AQUI PARA TESTAR RÁPIDO
# ============================
FB_TOKEN    = ""
APP_ID      = ""  # opcional: coloque seu App ID para validar com /debug_token
APP_SECRET  = ""  # opcional: coloque seu App Secret para validar com /debug_token
GRAPH_URL   = "https://graph.facebook.com"
API_VERSION = "v18.0" 

TIMEOUT = 12  # segundos

def debug_token(user_token: str, app_id: str, app_secret: str) -> Optional[dict]:
    """
    Valida o token no endpoint /debug_token.
    Retorna o JSON (dict) com os dados ou None em caso de erro.
    """
    if not (app_id and app_secret):
        print("[i] Pulando debug_token (APP_ID/APP_SECRET não definidos).")
        return None

    try:
        app_access_token = f"{app_id}|{app_secret}"
        url = f"{GRAPH_URL}/debug_token"
        params = {
            "input_token": user_token,
            "access_token": app_access_token
        }
        r = requests.get(url, params=params, timeout=TIMEOUT)
        print(f"[debug_token] HTTP {r.status_code}")
        data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"raw": r.text}
        print(json.dumps(data, indent=2, ensure_ascii=False))
        if not r.ok:
            print("[!] Falha no debug_token.")
            return None
        return data.get("data") or {}
    except Exception as e:
        print(f"[!] Erro em debug_token: {e}")
        return None


def call_me(user_token: str) -> Optional[dict]:
    """
    Chama /me com os campos básicos.
    """
    try:
        url = f"{GRAPH_URL}/me"
        params = {
            "fields": "id,name,email,picture",
            "access_token": user_token
        }
        r = requests.get(url, params=params, timeout=TIMEOUT)
        print(f"[/me] HTTP {r.status_code}")
        data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"raw": r.text}
        print(json.dumps(data, indent=2, ensure_ascii=False))
        if not r.ok:
            print("[!] Falha ao consultar /me.")
            return None
        return data
    except Exception as e:
        print(f"[!] Erro em /me: {e}")
        return None


def main():
    token = FB_TOKEN.strip() or (sys.argv[1].strip() if len(sys.argv) > 1 else "")
    if not token:
        token = input("Cole seu FB user access token: ").strip()
    if not token:
        print("[x] Sem token. Saindo.")
        sys.exit(1)

    # 1) (Opcional) validar com debug_token
    dbg = debug_token(token, APP_ID.strip(), APP_SECRET.strip())
    if dbg:
        print("\n== Resumo debug_token ==")
        print(" is_valid:", dbg.get("is_valid"))
        print(" app_id :", dbg.get("app_id"))
        print(" user_id:", dbg.get("user_id"))
        if not dbg.get("is_valid"):
            print("[x] Token inválido segundo o debug_token.")
            # continua mesmo assim para ver o erro de /me, se quiser
        # Se quiser exigir que o token seja do seu app:
        if APP_ID and str(dbg.get("app_id")) != str(APP_ID):
            print("[!] Atenção: token pertence a OUTRO App (wrong_app).")

    # 2) Chamar /me
    data = call_me(token)
    if data:
        print("\n== Resumo /me ==")
        print(" id     :", data.get("id"))
        print(" name   :", data.get("name"))
        print(" email  :", data.get("email"))
        pic = (data.get("picture") or {}).get("data", {}).get("url")
        print(" picture:", pic)
    else:
        print("[x] /me falhou.")

if __name__ == "__main__":
    main()
