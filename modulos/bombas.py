#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modulo: Seleccion y Calculo de Bombas
HDT = He + Hf (Hazen-Williams) + Hl (locales) + Hp (presion)
P   = (gamma * Q * HDT) / eta
Incluye seleccion automatica desde catalogo via seleccion_bombas.py
"""

import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
from .base_tab import BaseTab
from .seleccion_bombas import seleccionar, sugerir_tipo, BOMBAS_CATALOGO

# ── Constantes ────────────────────────────────────────────────────────────
TIPOS_BOMBA = [
    "Sumergible (pozo profundo)",
    "Centrifuga horizontal",
    "Centrifuga vertical",
    "Booster / presion",
    "Dosificadora",
    "Otro",
]

C_HW = {
    "PVC":          150,
    "Acero nuevo":  120,
    "Acero usado":  100,
    "Hierro fund.": 100,
    "Concreto":      90,
    "PEAD":         150,
}

K_ACC = {
    "Codo 90":          0.9,
    "Valv. compuerta":  0.1,
    "Valv. cheque":     2.0,
    "Entrada tuberia":  0.5,
    "Salida tuberia":   1.0,
}

HP_COM = [0.25, 0.33, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0,
          5.0, 7.5, 10.0, 15.0, 20.0, 25.0, 30.0, 50.0]


def _hp_comercial(p_hp):
    p_req = p_hp * 1.20
    for hp in HP_COM:
        if hp >= p_req:
            return hp
    return round(p_req, 1)


# ═════════════════════════════════════════════════════════════════════════
class BombasTab(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        if 'bombas' not in self.datos:
            self.datos['bombas'] = []
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Bombas")
        self._construir(tab)

    # ------------------------------------------------------------------
    def _construir(self, tab):
        paned = ttk.PanedWindow(tab, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        # ── Panel izquierdo: lista ──────────────────────────────────
        left = ttk.Frame(paned, width=200)
        paned.add(left, weight=1)

        ttk.Label(left, text="Sistemas de Bombeo",
                  font=('Arial', 9, 'bold')).pack(pady=4)

        self.lista_var = tk.StringVar()
        self.listbox = tk.Listbox(left, listvariable=self.lista_var,
                                  height=12, selectmode=tk.SINGLE,
                                  font=('Arial', 9))
        self.listbox.pack(fill=tk.BOTH, expand=True, padx=4)
        self.listbox.bind('<<ListboxSelect>>', self._on_select)

        bf = ttk.Frame(left)
        bf.pack(fill=tk.X, padx=4, pady=4)
        ttk.Button(bf, text="+ Agregar",  command=self._agregar).pack(side=tk.LEFT, padx=2)
        ttk.Button(bf, text="- Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=2)

        # ── Panel derecho: formulario con scroll ────────────────────
        right = ttk.Frame(paned)
        paned.add(right, weight=3)

        cv = tk.Canvas(right)
        sb = ttk.Scrollbar(right, orient="vertical", command=cv.yview)
        self.form = ttk.Frame(cv)
        self.form.bind("<Configure>",
                       lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.create_window((0, 0), window=self.form, anchor="nw")
        cv.configure(yscrollcommand=sb.set)
        cv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._idx = None
        self._w   = {}
        self._mostrar_vacio()

    # ------------------------------------------------------------------
    def _mostrar_vacio(self):
        for w in self.form.winfo_children(): w.destroy()
        ttk.Label(self.form,
                  text="Presiona '+ Agregar' para crear un sistema de bombeo\n"
                       "o selecciona uno de la lista.",
                  font=('Arial', 9, 'italic'), foreground='#888').pack(pady=30)

    def _agregar(self):
        s = self._sistema_default(f"Bomba {len(self.datos['bombas'])+1}")
        self.datos['bombas'].append(s)
        self._refresh_lista()
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(len(self.datos['bombas'])-1)
        self._on_select(None)

    def _eliminar(self):
        sel = self.listbox.curselection()
        if not sel: return
        self.datos['bombas'].pop(sel[0])
        self._refresh_lista()
        self._mostrar_vacio()
        self._idx = None

    def _refresh_lista(self):
        self.lista_var.set([s['nombre'] for s in self.datos['bombas']])

    def _on_select(self, event):
        sel = self.listbox.curselection()
        if not sel: return
        self._idx = sel[0]
        self._construir_form(self.datos['bombas'][self._idx])

    # ------------------------------------------------------------------
    def _sistema_default(self, nombre):
        return {
            'nombre': nombre, 'tipo': TIPOS_BOMBA[0],
            'Q_ls': 0.1, 'h_estatica': 10.0,
            'L_tuberia': 50.0, 'D_tuberia_mm': 25.0,
            'material': 'PVC',
            'n_codos90': 2, 'n_valv_comp': 1, 'n_cheques': 1,
            'h_presion': 0.0, 'eta': 0.65, 'fp': 0.90,
            'resultado': {},
        }

    # ------------------------------------------------------------------
    def _construir_form(self, s):
        for w in self.form.winfo_children(): w.destroy()
        self._w = {}

        def fila(parent, lbl, key, val, unidad='', norma=''):
            f = ttk.Frame(parent); f.pack(fill=tk.X, padx=5, pady=2)
            ttk.Label(f, text=lbl, width=30, anchor='w').pack(side=tk.LEFT)
            var = tk.StringVar(value=str(val))
            ttk.Entry(f, textvariable=var, width=12).pack(side=tk.LEFT, padx=4)
            ttk.Label(f, text=unidad, width=10, anchor='w').pack(side=tk.LEFT)
            if norma:
                ttk.Label(f, text=f'Norma: {norma}', foreground='#555',
                          font=('Arial', 8, 'italic')).pack(side=tk.LEFT)
            return var

        # ── Identificacion ────────────────────────────────────────────
        g0 = ttk.LabelFrame(self.form, text="Identificacion", padding=8)
        g0.pack(fill='x', padx=8, pady=4)

        f0 = ttk.Frame(g0); f0.pack(fill=tk.X, pady=2)
        ttk.Label(f0, text="Nombre / descripcion", width=30, anchor='w').pack(side=tk.LEFT)
        self._w['nombre'] = tk.StringVar(value=s['nombre'])
        ttk.Entry(f0, textvariable=self._w['nombre'], width=28).pack(side=tk.LEFT, padx=4)

        f1 = ttk.Frame(g0); f1.pack(fill=tk.X, pady=2)
        ttk.Label(f1, text="Tipo de bomba", width=30, anchor='w').pack(side=tk.LEFT)
        self._w['tipo'] = tk.StringVar(value=s['tipo'])
        ttk.Combobox(f1, textvariable=self._w['tipo'],
                     values=TIPOS_BOMBA, width=28, state='readonly').pack(side=tk.LEFT, padx=4)

        # ── Caudal ───────────────────────────────────────────────────
        g1 = ttk.LabelFrame(self.form, text="1. Caudal de Diseno", padding=8)
        g1.pack(fill='x', padx=8, pady=4)

        fc = ttk.Frame(g1); fc.pack(fill=tk.X, pady=2)
        self._w['usar_qmd'] = tk.BooleanVar(value=False)
        ttk.Checkbutton(fc, text="Usar QMD calculado en modulo Caudales",
                        variable=self._w['usar_qmd']).pack(side=tk.LEFT)

        self._w['Q_ls'] = fila(g1, "Caudal de bombeo (Q)", 'Q_ls',
                               s['Q_ls'], "L/s", "con margen 10-20% sobre QMD")

        # ── HDT ──────────────────────────────────────────────────────
        g2 = ttk.LabelFrame(self.form,
                             text="2. Altura Dinamica Total  HDT = He + Hf + Hl + Hp",
                             padding=8)
        g2.pack(fill='x', padx=8, pady=4)

        self._w['h_estatica']   = fila(g2, "Altura estatica (He)",   'h_estatica',
                                       s['h_estatica'],   "m",  "nivel dinamico + cota tanque")
        self._w['L_tuberia']    = fila(g2, "Longitud tuberia (L)",    'L_tuberia',
                                       s['L_tuberia'],    "m",  "")
        self._w['D_tuberia_mm'] = fila(g2, "Diametro tuberia (D)",    'D_tuberia_mm',
                                       s['D_tuberia_mm'], "mm", "25-100 mm tipico")

        fm = ttk.Frame(g2); fm.pack(fill=tk.X, pady=2)
        ttk.Label(fm, text="Material tuberia", width=30, anchor='w').pack(side=tk.LEFT)
        self._w['material'] = tk.StringVar(value=s['material'])
        ttk.Combobox(fm, textvariable=self._w['material'],
                     values=list(C_HW.keys()), width=18, state='readonly').pack(side=tk.LEFT, padx=4)
        ttk.Label(fm, text="C Hazen-Williams incluido", foreground='#555',
                  font=('Arial', 8, 'italic')).pack(side=tk.LEFT, padx=4)

        # Perdidas locales
        g2b = ttk.LabelFrame(self.form, text="2b. Perdidas Locales (accesorios)", padding=8)
        g2b.pack(fill='x', padx=8, pady=4)

        self._w['n_codos90']   = fila(g2b, "N codos 90°",           'n_codos90',
                                      s['n_codos90'],   "und", "K=0.9 c/u")
        self._w['n_valv_comp'] = fila(g2b, "N valvulas compuerta",  'n_valv_comp',
                                      s['n_valv_comp'], "und", "K=0.1 c/u")
        self._w['n_cheques']   = fila(g2b, "N valvulas cheque",     'n_cheques',
                                      s['n_cheques'],   "und", "K=2.0 c/u")
        self._w['h_presion']   = fila(g2b, "Presion requerida (Hp)", 'h_presion',
                                      s['h_presion'],   "m",  "0=gravedad | 20-40=hidrolavado")

        # ── Eficiencia ───────────────────────────────────────────────
        g3 = ttk.LabelFrame(self.form, text="3. Eficiencia y Potencia", padding=8)
        g3.pack(fill='x', padx=8, pady=4)

        self._w['eta'] = fila(g3, "Eficiencia bomba (η)",       'eta', s['eta'], "", "0.60-0.75")
        self._w['fp']  = fila(g3, "Factor potencia motor (fp)", 'fp',  s['fp'],  "", "0.85-0.95")

        ttk.Button(self.form, text="Calcular este sistema de bombeo",
                   command=self._calcular).pack(pady=10)

        self._frame_res = ttk.LabelFrame(self.form, text="Resultados", padding=8)
        self._frame_res.pack(fill='both', expand=True, padx=8, pady=4)

        if s.get('resultado'):
            self._mostrar_resultado(s['resultado'])

    # ------------------------------------------------------------------
    def _calcular(self):
        if self._idx is None: return
        s = self.datos['bombas'][self._idx]

        try:
            s['nombre']   = self._w['nombre'].get()
            s['tipo']     = self._w['tipo'].get()
            s['material'] = self._w['material'].get()

            # Caudal
            if self._w['usar_qmd'].get() and self.datos.get('caudales', {}).get('QMD'):
                Q_ls = self.datos['caudales']['QMD']
            else:
                Q_ls = float(self._w['Q_ls'].get())

            He     = float(self._w['h_estatica'].get())
            L      = float(self._w['L_tuberia'].get())
            D_mm   = float(self._w['D_tuberia_mm'].get())
            D_m    = D_mm / 1000
            mat    = s['material']
            n_c90  = int(float(self._w['n_codos90'].get()))
            n_vc   = int(float(self._w['n_valv_comp'].get()))
            n_ch   = int(float(self._w['n_cheques'].get()))
            Hp     = float(self._w['h_presion'].get())
            eta    = float(self._w['eta'].get())
            fp     = float(self._w['fp'].get())

            s.update({'Q_ls': Q_ls, 'h_estatica': He, 'L_tuberia': L,
                      'D_tuberia_mm': D_mm, 'n_codos90': n_c90,
                      'n_valv_comp': n_vc, 'n_cheques': n_ch,
                      'h_presion': Hp, 'eta': eta, 'fp': fp})

            Q_m3s = Q_ls / 1000
            C     = C_HW.get(mat, 140)

            # Velocidad
            A_t = np.pi * (D_m/2)**2
            V_t = Q_m3s / A_t if A_t > 0 else 0

            # Hazen-Williams
            Hf = 10.67 * L * (Q_m3s**1.852) / ((C**1.852) * (D_m**4.87))

            # Perdidas locales
            K_total = (n_c90 * K_ACC["Codo 90"] +
                       n_vc  * K_ACC["Valv. compuerta"] +
                       n_ch  * K_ACC["Valv. cheque"] +
                       K_ACC["Entrada tuberia"] +
                       K_ACC["Salida tuberia"])
            Hl = K_total * (V_t**2) / (2*9.81)

            HDT = He + Hf + Hl + Hp

            # Potencia
            P_hid = 9810 * Q_m3s * HDT
            P_eje = P_hid / eta
            P_ele = P_eje / fp
            P_hp  = P_ele / 745.7
            P_kw  = P_ele / 1000
            hp_c  = _hp_comercial(P_hp)

            Re = V_t * D_m / 1.003e-6

            # ── Seleccion desde catalogo ──────────────────────────────
            tipo_sugerido = sugerir_tipo(Q_ls, HDT)
            seleccion = seleccionar(Q_ls, HDT, s['tipo'])

            resultado = {
                'nombre': s['nombre'], 'tipo': s['tipo'],
                'Q_ls': Q_ls, 'Q_m3s': Q_m3s,
                'He': He, 'Hf': Hf, 'Hl': Hl, 'Hp': Hp, 'HDT': HDT,
                'V_t': V_t, 'D_mm': D_mm, 'C_HW': C, 'Re': Re,
                'K_total': K_total,
                'P_hid_W': P_hid, 'P_eje_W': P_eje,
                'P_elec_W': P_ele, 'P_hp': P_hp, 'P_kw': P_kw,
                'hp_comercial': hp_c, 'eta': eta, 'fp': fp,
                'tipo_sugerido': tipo_sugerido,
                'seleccion': seleccion,
            }
            s['resultado'] = resultado
            self._refresh_lista()
            self._mostrar_resultado(resultado)

            bomba_msg = ''
            if seleccion.get('bomba'):
                b = seleccion['bomba']
                bomba_msg = f"\nModelo sugerido: {b['modelo']}  {b['hp']} HP"

            messagebox.showinfo("OK",
                f"{s['nombre']} calculada\n"
                f"HDT = {HDT:.2f} m  |  Q = {Q_ls:.4f} L/s\n"
                f"P = {P_hp:.3f} HP  →  Comercial: {hp_c} HP"
                f"{bomba_msg}")

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    # ------------------------------------------------------------------
    def _mostrar_resultado(self, r):
        self._limpiar_frame(self._frame_res)

        ok_v   = "OK" if 0.5 <= r['V_t'] <= 3.0 else "REVISAR"
        col_v  = '#0066cc' if ok_v == 'OK' else '#cc0000'

        filas = [
            ("-- HIDRAULICA", ""),
            ("Caudal Q",            f"{r['Q_ls']:.4f} L/s  =  {r['Q_m3s']:.6f} m3/s"),
            ("Velocidad tuberia",   f"{r['V_t']:.3f} m/s  [{ok_v}]  Norma: 0.5-3.0 m/s"),
            ("Reynolds",           f"{r['Re']:.0f}"),
            ("C Hazen-Williams",   f"{r['C_HW']}"),
            ("", ""),
            ("-- ALTURA DINAMICA TOTAL (HDT)", ""),
            ("He  altura estatica", f"{r['He']:.2f} m"),
            ("Hf  friccion (HW)",  f"{r['Hf']:.4f} m"),
            ("Hl  locales",        f"{r['Hl']:.4f} m  (K_total={r['K_total']:.1f})"),
            ("Hp  presion req.",   f"{r['Hp']:.2f} m"),
            ("HDT TOTAL",          f"{r['HDT']:.3f} m"),
            ("", ""),
            ("-- POTENCIA", ""),
            ("P hidraulica",       f"{r['P_hid_W']:.2f} W"),
            ("P en el eje",        f"{r['P_eje_W']:.2f} W  (eta={r['eta']})"),
            ("P electrica",        f"{r['P_elec_W']:.2f} W  =  {r['P_kw']:.4f} kW"),
            ("P calculada",        f"{r['P_hp']:.4f} HP"),
            ("P COMERCIAL (+20%)", f"{r['hp_comercial']:.2f} HP"),
        ]

        # ── Seleccion catalogo ────────────────────────────────────────
        sel = r.get('seleccion', {})
        filas += [("", ""), ("-- SELECCION DE CATALOGO", "")]

        filas.append(("Tipo sugerido por caudal/HDT", sel.get('tipo_sugerido', '-')))
        filas.append(("Tipo usado en busqueda",       sel.get('tipo_usado', '-')))

        bomba = sel.get('bomba')
        if bomba:
            filas += [
                ("Modelo seleccionado",  bomba['modelo']),
                ("Tipo de bomba",        bomba['tipo']),
                ("Q nominal catalogo",   f"{bomba['Q']} L/s"),
                ("H nominal catalogo",   f"{bomba['H']} m"),
                ("Potencia catalogo",    f"{bomba['hp']} HP"),
                ("Margen Q",             f"{(bomba['Q']-r['Q_ls']):.3f} L/s excedente"),
                ("Margen H",             f"{(bomba['H']-r['HDT']):.2f} m excedente"),
            ]
        else:
            filas.append(("ADVERTENCIA",
                          "Sin bomba en catalogo — revisar Q/HDT o ampliar base de datos"))

        self._mostrar_resultados(self._frame_res, filas)
