#!/usr/bin/env python3
"""
Actualiza automáticamente los datos oficiales de la RFFM (actas, clasificaciones,
rachas y calendarios) para Periso C.F. 'A' y A.D. Unión Adarve, y regenera
index.html (versión pública) y opcionalmente seguimiento_rffm.html (versión privada local).
"""

import datetime
import json
import os
import re
import sys
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "unified_teams.json")
PUBLIC_HTML = os.path.join(BASE_DIR, "index.html")
PERISO_ONLY_HTML = os.path.join(BASE_DIR, "periso", "index.html")
PRIVATE_HTML = os.path.join(BASE_DIR, "seguimiento_rffm.html")

TEAMS_CFG = [
    {
        "key": "periso",
        "keyword": "PERISO",
        "comp": "26738049",
        "grupo": "26738050",
        "temporada": "22",
        "is_periso": True,
    },
    {
        "key": "adarve",
        "keyword": "ADARVE",
        "comp": "26737887",
        "grupo": "26737888",
        "temporada": "22",
        "is_periso": False,
    },
]


def fetch_next_data(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; RFFM-Tracker/1.0)"
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", errors="replace")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.DOTALL)
    if not m:
        return {}
    return json.loads(m.group(1)).get("props", {}).get("pageProps", {})


def build_match_entry(game, jornada_num, is_periso):
    keyword = "PERISO" if is_periso else "ADARVE"
    is_local = keyword in (game.get("equipo_local") or "").upper()
    g_local = int(game.get("goles_local") or 0)
    g_visit = int(game.get("goles_visitante") or 0)

    if is_local:
        res = "V" if g_local > g_visit else ("E" if g_local == g_visit else "D")
    else:
        res = "V" if g_visit > g_local else ("E" if g_local == g_visit else "D")

    jugs = game.get("jugadores_equipo_local" if is_local else "jugadores_equipo_visitante") or []
    tit, sup = [], []
    for p in jugs:
        item = {
            "id": p.get("codjugador"),
            "dorsal": p.get("dorsal"),
            "nombre": p.get("nombre_jugador"),
            "capitan": p.get("capitan") == "1",
            "portero": p.get("portero") == "1",
        }
        if p.get("titular") == "1":
            tit.append(item)
        else:
            sup.append(item)

    tit.sort(key=lambda x: int(x["dorsal"]) if str(x["dorsal"]).isdigit() else 99)
    sup.sort(key=lambda x: int(x["dorsal"]) if str(x["dorsal"]).isdigit() else 99)

    g_team_raw = game.get("goles_equipo_local" if is_local else "goles_equipo_visitante") or []
    g_rival_raw = game.get("goles_equipo_visitante" if is_local else "goles_equipo_local") or []

    goles_equipo = [
        {
            "id": g.get("codjugador"),
            "nombre": g.get("nombre_jugador"),
            "minuto": g.get("minuto"),
            "tipo": g.get("tipo_gol"),
        }
        for g in g_team_raw
    ]
    goles_rival = [
        {
            "nombre": g.get("nombre_jugador"),
            "minuto": g.get("minuto"),
            "tipo": g.get("tipo_gol"),
        }
        for g in g_rival_raw
    ]

    t_team_raw = game.get("tarjetas_equipo_local" if is_local else "tarjetas_equipo_visitante") or []
    tarjetas_equipo = []
    for c in t_team_raw:
        tipo = "amarilla"
        if c.get("segunda_amarilla") == "1":
            tipo = "doble_amarilla"
        elif c.get("codigo_tipo_amonestacion") != "100":
            tipo = "roja"
        tarjetas_equipo.append(
            {
                "id": c.get("codjugador"),
                "nombre": c.get("nombre_jugador"),
                "minuto": c.get("minuto"),
                "tipo": tipo,
            }
        )

    arbitros = game.get("arbitros_partido") or []
    arbitro_str = arbitros[0].get("nombre_arbitro") if arbitros else "—"
    entrenador = (game.get("entrenador_local" if is_local else "entrenador_visitante") or "").strip()
    if is_periso:
        esquema = "1-5-3-2" if jornada_num <= 6 else "1-4-3-3"
    else:
        esquema = game.get("esquema_local" if is_local else "esquema_visitante") or "1-4-3-3"

    return {
        "jornada": jornada_num,
        "codacta": game.get("codacta"),
        "fecha": game.get("fecha"),
        "hora": game.get("hora"),
        "campo": game.get("campo"),
        "is_local": is_local,
        "local": game.get("equipo_local"),
        "visitante": game.get("equipo_visitante"),
        "goles_local": g_local,
        "goles_visitante": g_visit,
        "resultado": res,
        "esquema": esquema,
        "entrenador": entrenador,
        "arbitro": arbitro_str,
        "titulares": tit,
        "suplentes": sup,
        "goles_equipo": goles_equipo,
        "goles_rival": goles_rival,
        "tarjetas_equipo": tarjetas_equipo,
    }


def format_standings(raw_list, keyword):
    res = []
    for row in raw_list:
        is_t = keyword in (row.get("nombre") or "").upper()
        res.append(
            {
                "pos": int(row.get("posicion", 0)),
                "nombre": row.get("nombre"),
                "pts": int(row.get("puntos", 0)),
                "pj": int(row.get("jugados", 0)),
                "pg": int(row.get("ganados", 0)),
                "pe": int(row.get("empatados", 0)),
                "pp": int(row.get("perdidos", 0)),
                "gf": int(row.get("goles_a_favor", 0)),
                "gc": int(row.get("goles_en_contra", 0)),
                "is_target": is_t,
                "racha": [x.get("tipo", "") for x in (row.get("racha_partidos") or [])],
            }
        )
    return res


def extract_all_matches(rounds):
    out = []
    for r in rounds:
        j = int(r.get("codjornada", 0))
        for eq in r.get("equipos") or []:
            gc_str = str(eq.get("goles_casa", "")).strip()
            gv_str = str(eq.get("goles_visitante", "")).strip()
            gl = int(gc_str) if gc_str.isdigit() else None
            gv = int(gv_str) if gv_str.isdigit() else None
            out.append(
                {
                    "j": j,
                    "f": eq.get("fecha", ""),
                    "h": eq.get("hora", ""),
                    "c": (eq.get("campo") or "").replace("(HA)(HA)", "(HA)").strip(),
                    "l": (eq.get("equipo_local") or "").strip(),
                    "v": (eq.get("equipo_visitante") or "").strip(),
                    "gl": gl,
                    "gv": gv,
                    "a": eq.get("codacta", ""),
                }
            )
    out.sort(key=lambda x: x["j"])
    return out


def update_team(team_data, cfg):
    cal_url = f"https://www.rffm.es/competicion/calendario?temporada={cfg['temporada']}&tipojuego=1&competicion={cfg['comp']}&grupo={cfg['grupo']}"
    clas_url = f"https://www.rffm.es/competicion/clasificaciones?temporada={cfg['temporada']}&tipojuego=1&competicion={cfg['comp']}&grupo={cfg['grupo']}"

    cal_pp = fetch_next_data(cal_url)
    rounds = (cal_pp.get("calendar") or {}).get("rounds") or []
    if not rounds:
        print(f"WARN: No rounds fetched for {cfg['key']}")
        return

    clas_pp = fetch_next_data(clas_url)
    st_raw = (clas_pp.get("standings") or {}).get("clasificacion") or []
    if st_raw:
        team_data["standings"] = format_standings(st_raw, cfg["keyword"])

    team_data["allMatches"] = extract_all_matches(rounds)

    played_by_j = {m["jornada"]: m for m in team_data.get("played", [])}
    upcoming = []

    for r in rounds:
        j = int(r.get("codjornada", 0))
        for eq in r.get("equipos") or []:
            loc = (eq.get("equipo_local") or "").strip()
            vis = (eq.get("equipo_visitante") or "").strip()
            if cfg["keyword"] not in loc.upper() and cfg["keyword"] not in vis.upper():
                continue

            is_local = cfg["keyword"] in loc.upper()
            codacta = eq.get("codacta", "")
            gc_str = str(eq.get("goles_casa", "")).strip()
            gv_str = str(eq.get("goles_visitante", "")).strip()
            has_score = gc_str.isdigit() and gv_str.isdigit()

            existing = played_by_j.get(j)
            is_past_or_today = False
            fecha_str = (eq.get("fecha") or "").strip()
            if fecha_str:
                try:
                    d_match = datetime.datetime.strptime(fecha_str, "%d-%m-%Y").date()
                    is_past_or_today = d_match <= datetime.date.today()
                except ValueError:
                    pass

            needs_fetch = (existing is None and (has_score or is_past_or_today)) or (existing is not None and existing.get("acta_pendiente"))

            if needs_fetch and codacta:
                print(f"[{cfg['key']}] Checking acta J{j} ({codacta})...")
                game = fetch_next_data(f"https://www.rffm.es/acta-partido/{codacta}").get("game")
                if game and str(game.get("acta_cerrada")) == "1":
                    played_by_j[j] = build_match_entry(game, j, cfg["is_periso"])
                    existing = played_by_j[j]
                    # Also ensure allMatches reflects the closed score
                    for am in team_data["allMatches"]:
                        if am["j"] == j and (cfg["keyword"] in am["l"].upper() or cfg["keyword"] in am["v"].upper()):
                            am["gl"] = existing["goles_local"]
                            am["gv"] = existing["goles_visitante"]

            if existing is None:
                upcoming.append(
                    {
                        "jornada": j,
                        "codacta": codacta,
                        "fecha": eq.get("fecha", ""),
                        "hora": eq.get("hora", ""),
                        "campo": (eq.get("campo") or "").replace("(HA)(HA)", "(HA)").strip(),
                        "is_local": is_local,
                        "local": loc,
                        "visitante": vis,
                    }
                )

    played_list = sorted(played_by_j.values(), key=lambda x: x["jornada"])
    upcoming.sort(key=lambda x: x["jornada"])

    team_data["played"] = played_list
    team_data["upcoming"] = upcoming
    if played_list:
        team_data["currentRound"] = played_list[-1]["jornada"] + 1


def inject_teams_into_html(html_path, unified):
    if not os.path.exists(html_path):
        return
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    teams_json_str = json.dumps(unified, ensure_ascii=False)
    html = re.sub(
        r"const TEAMS = \{.*?\};\n",
        lambda _: f"const TEAMS = {teams_json_str};\n",
        html,
        count=1,
        flags=re.DOTALL,
    )

    latest_j = max(
        len(unified.get("periso", {}).get("played", [])),
        len(unified.get("adarve", {}).get("played", [])),
    )
    html = re.sub(r"Jornada actual: J\d+", f"Jornada actual: J{latest_j}", html)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Updated HTML: {html_path} (latest_j=J{latest_j})")


def main():
    public_only = "--public-only" in sys.argv
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        unified = json.load(f)

    for cfg in TEAMS_CFG:
        update_team(unified[cfg["key"]], cfg)

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(unified, f, indent=2, ensure_ascii=False)
    print(f"Saved {DATA_PATH}")

    inject_teams_into_html(PUBLIC_HTML, unified)
    inject_teams_into_html(PERISO_ONLY_HTML, {"periso": unified["periso"]})
    if not public_only and os.path.exists(PRIVATE_HTML):
        inject_teams_into_html(PRIVATE_HTML, unified)


if __name__ == "__main__":
    main()
