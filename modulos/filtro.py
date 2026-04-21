#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Filtro Dual (Arena + Antracita)"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabFiltro(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Filtro Dual")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "L/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['tasa_filtr']     = self._crear_campo_entrada(input_frame, "Tasa de filtracion",           250,   "m3/m2.d", "180-350 lecho mixto  Res.330 Art.114")
        self.e['num_filtros']    = self._crear_campo_entrada(input_frame, "Numero minimo de filtros",     4,     "und",     "min 4")
        self.e['vel_lavado']     = self._crear_campo_entrada(input_frame, "Velocidad de lavado",          0.694, "m/min",   "0.6 - 1.0 m/min")
        self.e['long_arena']     = self._crear_campo_entrada(input_frame, "Longitud capa arena",          0.25,  "m",       "")
        self.e['long_antracita'] = self._crear_campo_entrada(input_frame, "Longitud capa antracita",      0.45,  "m",       "")
        self.e['long_grava']     = self._crear_campo_entrada(input_frame, "Longitud capa grava",          0.4,   "m",       "")

        ttk.Button(input_frame, text="Calcular Filtro Dual",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        qmd_ls = self.datos.get('caudales', {}).get('QMD')
        if qmd_ls is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        self.var_qmd.set(f"{qmd_ls:.4f}")

        try:
            tf     = float(self.e['tasa_filtr'].get())
            nf_min = int(self.e['num_filtros'].get())
            vl     = float(self.e['vel_lavado'].get())
            la     = float(self.e['long_arena'].get())
            lant   = float(self.e['long_antracita'].get())
            lg     = float(self.e['long_grava'].get())

            q_m3d       = (qmd_ls * 86400) / 1000
            AT          = q_m3d / tf
            Af          = AT / nf_min
            ancho       = np.sqrt(Af / 2)
            largo       = 2 * ancho
            lecho_total = la + lant
            vf_mmin     = ((qmd_ls / 1000) / Af) * 60
            expansion   = 30

            self.datos['filtro'] = {
                'qmd_ls': qmd_ls, 'qmd_m3d': q_m3d, 'tasa_filtr': tf,
                'num_filtros': nf_min, 'vel_lavado': vl,
                'area_total': AT, 'area_filtro': Af,
                'ancho': ancho, 'largo': largo,
                'long_arena': la, 'long_antracita': lant, 'long_grava': lg,
                'lecho_total': lecho_total, 'vel_filtr': vf_mmin,
                'expansion': expansion
            }

            ok_vl    = "OK" if 0.6 <= vl <= 1.0 else "NO cumple"
            ok_lecho = "OK" if 0.6 <= lecho_total <= 0.8 else "NO cumple"
            ok_vf    = "OK" if 0.1 <= vf_mmin <= 0.6 else "NO cumple"
            ok_exp   = "OK" if 20 <= expansion <= 40 else "NO cumple"

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",               f"{qmd_ls:.4f} L/s"),
                ("Caudal diario",           f"{q_m3d:.1f} m3/d"),
                ("Area total filtros",      f"{AT:.2f} m2"),
                ("Area por filtro",         f"{Af:.2f} m2"),
                ("", ""),
                ("-- Dimensiones por filtro", ""),
                ("Ancho",                   f"{ancho:.3f} m"),
                ("Largo",                   f"{largo:.3f} m"),
                ("N filtros",               f"{nf_min} und"),
                ("", ""),
                ("-- Medios filtrantes", ""),
                ("Arena",                   f"{la} m"),
                ("Antracita",               f"{lant} m"),
                ("Grava",                   f"{lg} m"),
                ("Lecho arena+antracita",   f"{lecho_total:.2f} m  [{ok_lecho}]  Norma: 0.6-0.8 m"),
                ("", ""),
                ("-- Operacion", ""),
                ("Vel. filtracion",         f"{vf_mmin:.3f} m/min  [{ok_vf}]  Norma: 0.1-0.6 m/min"),
                ("Vel. lavado",             f"{vl:.3f} m/min  [{ok_vl}]  Norma: 0.6-1.0 m/min"),
                ("Expansion aprox.",        f"{expansion}%  [{ok_exp}]  Norma: 20-40%"),
            ])
            messagebox.showinfo("Calculo Exitoso", "Filtro dual calculado")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
