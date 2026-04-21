#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modulo interno: seleccion_bombas
Selecciona bomba tipo catalogo compatible con arquitectura sin GUI.
"""

import math

BOMBAS_CATALOGO = [
    {"modelo": "CPm 100",    "tipo": "Centrifuga horizontal",        "Q": 1.5,  "H": 20,  "hp": 0.75},
    {"modelo": "CPm 158",    "tipo": "Centrifuga horizontal",        "Q": 3.0,  "H": 30,  "hp": 1.5},
    {"modelo": "4SR 2/13",   "tipo": "Sumergible (pozo profundo)",   "Q": 2.0,  "H": 60,  "hp": 2.0},
    {"modelo": "4SR 4/20",   "tipo": "Sumergible (pozo profundo)",   "Q": 4.0,  "H": 80,  "hp": 5.0},
    {"modelo": "CR 5-8",     "tipo": "Centrifuga vertical",          "Q": 5.0,  "H": 50,  "hp": 3.0},
    {"modelo": "CR 10-10",   "tipo": "Centrifuga vertical",          "Q": 10.0, "H": 70,  "hp": 7.5},
    {"modelo": "Booster 3HM","tipo": "Booster / presion",            "Q": 3.5,  "H": 40,  "hp": 2.0},
    {"modelo": "DDE",        "tipo": "Dosificadora",                 "Q": 0.05, "H": 10,  "hp": 0.1},
    # Rango pequeño para plantas <1 L/s
    {"modelo": "CPm 60",     "tipo": "Centrifuga horizontal",        "Q": 0.5,  "H": 10,  "hp": 0.25},
    {"modelo": "CPm 80",     "tipo": "Centrifuga horizontal",        "Q": 0.8,  "H": 15,  "hp": 0.5},
    {"modelo": "3SR 2/8",    "tipo": "Sumergible (pozo profundo)",   "Q": 0.5,  "H": 40,  "hp": 0.5},
    {"modelo": "3SR 2/14",   "tipo": "Sumergible (pozo profundo)",   "Q": 0.8,  "H": 60,  "hp": 1.0},
    {"modelo": "Booster 1HM","tipo": "Booster / presion",            "Q": 1.0,  "H": 25,  "hp": 0.5},
]


def _error(Q_req, H_req, bomba):
    eQ = (Q_req - bomba["Q"]) / max(Q_req, 1e-6)
    eH = (H_req - bomba["H"]) / max(H_req, 1e-6)
    return math.sqrt(eQ**2 + eH**2)


def sugerir_tipo(Q_ls, HDT):
    if Q_ls < 0.1:
        return "Dosificadora"
    elif HDT > 50:
        return "Sumergible (pozo profundo)"
    elif 20 < HDT <= 50:
        return "Centrifuga vertical"
    elif HDT <= 20:
        return "Centrifuga horizontal"
    else:
        return "Booster / presion"


def seleccionar_bomba(Q_ls, HDT, tipo=None):
    candidatas = []
    for b in BOMBAS_CATALOGO:
        if tipo and tipo != "Otro":
            if b["tipo"] != tipo:
                continue
        if b["Q"] >= Q_ls and b["H"] >= HDT:
            d = b.copy()
            d["error"] = _error(Q_ls, HDT, b)
            candidatas.append(d)
    if not candidatas:
        return None
    return min(candidatas, key=lambda x: x["error"])


def seleccionar(Q_ls, HDT, tipo_usuario=None):
    tipo_sugerido = sugerir_tipo(Q_ls, HDT)
    tipo_final    = tipo_usuario if tipo_usuario and tipo_usuario != "Otro" else tipo_sugerido
    bomba         = seleccionar_bomba(Q_ls, HDT, tipo_final)
    # Si con el tipo no hay candidata, intentar sin filtro de tipo
    if not bomba:
        bomba = seleccionar_bomba(Q_ls, HDT, None)
    return {
        "entrada":       {"Q_ls": Q_ls, "HDT": HDT},
        "tipo_usuario":  tipo_usuario,
        "tipo_sugerido": tipo_sugerido,
        "tipo_usado":    tipo_final,
        "bomba":         bomba,
    }
