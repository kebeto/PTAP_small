#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Sistema de Desinfeccion con Cloro"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabDesinfeccion(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Desinfeccion")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "L/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['t10']           = self._crear_campo_entrada(input_frame, "Tiempo efectivo T10",            15,  "min",  "")
        self.e['factor_efic']   = self._crear_campo_entrada(input_frame, "Factor de eficiencia",           0.4, "",     "0.4 con 4 bafles")
        self.e['demanda_cl']    = self._crear_campo_entrada(input_frame, "Demanda de cloro",               4.3, "mg/L", "")
        self.e['residual_cl']   = self._crear_campo_entrada(input_frame, "Residual de cloro deseado",      0.5, "mg/L", "1.0-2.0 mg/L  Res.330 Art.121")
        self.e['conc_solucion'] = self._crear_campo_entrada(input_frame, "Concentracion solucion madre",   5,   "g/L",  "")
        self.e['altura_tanque'] = self._crear_campo_entrada(input_frame, "Altura tanque contacto",         3,   "m",    "")

        ttk.Button(input_frame, text="Calcular Sistema Desinfeccion",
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
            t10  = float(self.e['t10'].get())
            fe   = float(self.e['factor_efic'].get())
            dc   = float(self.e['demanda_cl'].get())
            res  = float(self.e['residual_cl'].get())
            cm   = float(self.e['conc_solucion'].get())
            ht   = float(self.e['altura_tanque'].get())

            t_corr        = t10 / fe
            dosis         = dc + res
            q_ld          = qmd_ls * 86400
            masa_kg_dia   = (dosis * q_ld) / 1e6
            vol_sol_madre = (masa_kg_dia / cm) * 1000
            q_dos         = vol_sol_madre / 24
            vol_tanque    = (qmd_ls * t_corr * 60) / 1000
            area_tanque   = vol_tanque / ht
            largo = np.sqrt(area_tanque * 2)
            ancho = largo / 2

            self.datos['desinfeccion'] = {
                'caudal_ls': qmd_ls, 'caudal_ld': q_ld,
                't10': t10, 'factor_efic': fe, 't_corregido': t_corr,
                'demanda_cl': dc, 'residual_cl': res, 'dosis': dosis,
                'masa_kg_dia': masa_kg_dia, 'conc_solucion': cm,
                'vol_sol_madre': vol_sol_madre, 'q_dosificacion': q_dos,
                'vol_tanque': vol_tanque, 'altura_tanque': ht,
                'area_tanque': area_tanque, 'largo_tanque': largo,
                'ancho_tanque': ancho
            }

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",               f"{qmd_ls:.4f} L/s"),
                ("Caudal diario",           f"{q_ld:.0f} L/dia"),
                ("", ""),
                ("-- Dosificacion", ""),
                ("Tiempo corregido",        f"{t_corr:.1f} min"),
                ("Dosis inicial D",         f"{dosis:.1f} mg/L"),
                ("Masa cloro diaria",       f"{masa_kg_dia:.3f} kg/dia"),
                ("", ""),
                ("-- Sistema dosificacion", ""),
                ("Vol. solucion madre",     f"{vol_sol_madre:.3f} L/dia"),
                ("Caudal dosificacion",     f"{q_dos:.1f} L/h"),
                ("", ""),
                ("-- Tanque de contacto", ""),
                ("Volumen",                 f"{vol_tanque:.2f} m3"),
                ("Area",                    f"{area_tanque:.2f} m2"),
                ("Largo",                   f"{largo:.3f} m"),
                ("Ancho",                   f"{ancho:.3f} m"),
                ("Altura",                  f"{ht} m"),
            ])
            messagebox.showinfo("Calculo Exitoso", "Sistema de desinfeccion calculado")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
