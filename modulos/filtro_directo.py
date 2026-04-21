#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Filtro Directo a Presion (Lecho Mixto)"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabFiltroDirecto(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Filtro Directo")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "m3/dia")

        grp1 = ttk.LabelFrame(sf, text="1. Parametros de Filtracion", padding=10)
        grp1.pack(fill='x', padx=10, pady=5)
        self.e = {}
        self.e['tasa_op']      = self._crear_campo_entrada(grp1, "Tasa de operacion (T)",         180,  "m3/m2.d", "180-350 lecho mixto  Res.330 Art.114")
        self.e['num_unidades'] = self._crear_campo_entrada(grp1, "Numero de unidades (N)",          2,   "und",     "min 2")

        grp2 = ttk.LabelFrame(sf, text="2. Parametros de Retrolavado", padding=10)
        grp2.pack(fill='x', padx=10, pady=5)
        self.e['tasa_lavado']  = self._crear_campo_entrada(grp2, "Tasa de retrolavado (Tr)",      860,  "m3/m2.d", "Res.330 Art.114")
        self.e['t_lavado']     = self._crear_campo_entrada(grp2, "Tiempo de retrolavado",          10,   "min",     "10 - 15 min")

        grp3 = ttk.LabelFrame(sf, text="3. Verificacion Tanque Contacto / Ct = K  (Res.330 Art.121)", padding=10)
        grp3.pack(fill='x', padx=10, pady=5)
        self.e['conc_cloro']   = self._crear_campo_entrada(grp3, "Concentracion cloro (C)",        2.0, "mg/L",    "1.0-2.0 mg/L")
        self.e['Kt']           = self._crear_campo_entrada(grp3, "Constante Ct = K  (Tabla 14)",   32,  "mg.min/L","Res.330/2017")
        self.e['vol_tanque']   = self._crear_campo_entrada(grp3, "Volumen tanque propuesto",       2000,"L",       "")

        ttk.Button(sf, text="Calcular Filtro Directo",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        qmd_ls = self.datos.get('caudales', {}).get('QMD')
        if qmd_ls is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        Qs_m3d = qmd_ls * 86400 / 1000
        self.var_qmd.set(f"{Qs_m3d:.4f}")

        try:
            T        = float(self.e['tasa_op'].get())
            N        = int(self.e['num_unidades'].get())
            Tr       = float(self.e['tasa_lavado'].get())
            t_lav    = float(self.e['t_lavado'].get())
            C        = float(self.e['conc_cloro'].get())
            K        = float(self.e['Kt'].get())
            Vol_tank = float(self.e['vol_tanque'].get())

            As       = Qs_m3d / (T * N)
            D_m      = np.sqrt(4 * As / np.pi)
            D_in     = D_m / 0.0254
            D_com_in = round(D_in)
            D_com_m  = D_com_in * 0.0254
            As_com   = np.pi * (D_com_m/2)**2
            Q_real   = As_com * T * N

            Qr_m3d   = Tr * As_com
            Qr_lpm   = Qr_m3d * 1000 / (24*60)
            Vr_L     = Qr_lpm * t_lav
            Vr_total = Vr_L * N

            t_ct_min = K / C
            t_ct_s   = t_ct_min * 60
            Qs_ls    = qmd_ls
            Vol_min  = Qs_ls * t_ct_s / 1000   # m3 -> L (Qs en L/s * s = L)
            cumple   = Vol_tank >= Vol_min

            self.datos['filtro_directo'] = {
                'caudal_m3d': Qs_m3d, 'tasa_op': T, 'num_unidades': N,
                'area_superficial': As, 'diametro_calc_m': D_m,
                'diametro_calc_in': D_in, 'diametro_com_in': D_com_in,
                'diametro_com_m': D_com_m, 'area_com': As_com,
                'q_real_m3d': Q_real, 'tasa_lavado': Tr,
                't_lavado_min': t_lav, 'q_retrolavado_m3d': Qr_m3d,
                'q_retrolavado_lpm': Qr_lpm, 'vol_retrolavado_L': Vr_L,
                'vol_retrolavado_total_L': Vr_total,
                'conc_cloro': C, 'K': K,
                't_contacto_min': t_ct_min, 'vol_minimo_L': Vol_min,
                'vol_tanque_L': Vol_tank, 'cumple_contacto': cumple,
            }

            ok_tasa = "OK" if 180 <= T <= 350 else "NO cumple"
            ok_tr   = "OK" if 10 <= t_lav <= 15 else "NO cumple"
            ok_ct   = "OK" if cumple else "NO cumple - aumentar volumen"

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",                   f"{Qs_m3d:.4f} m3/dia  ({qmd_ls:.4f} L/s)"),
                ("", ""),
                ("-- FILTRACION", ""),
                ("Tasa de operacion",            f"{T:.0f} m3/m2.d  [{ok_tasa}]  Norma: 180-350"),
                ("Area superficial requerida",  f"{As:.4f} m2"),
                ("Diametro calculado",           f"{D_m:.4f} m  ({D_in:.2f} pulg)"),
                ("Diametro comercial adoptado",  f"{D_com_in:.0f} pulgadas = {D_com_m:.3f} m"),
                ("Area comercial por filtro",    f"{As_com:.4f} m2"),
                ("N filtros",                   f"{N} und"),
                ("Caudal real con filtro com.",  f"{Q_real:.2f} m3/dia"),
                ("", ""),
                ("-- RETROLAVADO", ""),
                ("Tiempo de retrolavado",        f"{t_lav:.0f} min  [{ok_tr}]  Norma: 10-15 min"),
                ("Caudal retro por filtro",      f"{Qr_m3d:.2f} m3/d = {Qr_lpm:.2f} L/min"),
                ("Vol. retro por filtro",        f"{Vr_L:.0f} L"),
                (f"Vol. retro total ({N} filtros)", f"{Vr_total:.0f} L"),
                ("", ""),
                ("-- CONTACTO / DESINFECCION (Ct=K)", ""),
                ("Concentracion cloro C",        f"{C:.1f} mg/L"),
                ("Constante K",                 f"{K:.0f} mg.min/L"),
                ("Tiempo contacto t = K/C",     f"{t_ct_min:.1f} min  ({t_ct_s:.0f} s)"),
                ("Volumen minimo requerido",     f"{Vol_min:.2f} L"),
                ("Volumen tanque propuesto",     f"{Vol_tank:.0f} L"),
                ("Verificacion",                f"[{ok_ct}]"),
            ])
            titulo = "Calculo Exitoso" if cumple else "Revisar tanque"
            msg = "Filtro directo OK." if cumple else \
                  f"El tanque ({Vol_tank:.0f} L) es insuficiente. Minimo: {Vol_min:.1f} L"
            messagebox.showinfo(titulo, msg)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
