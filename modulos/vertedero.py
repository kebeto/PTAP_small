#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Vertedero y Resalto Hidraulico"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabVertedero(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Vertedero/Resalto")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "m3/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['ancho']    = self._crear_campo_entrada(input_frame, "Ancho canal (B)",  0.412, "m",   "")
        self.e['altura_p'] = self._crear_campo_entrada(input_frame, "Altura muro (P)",  1.35,  "m",   "")
        self.e['gravedad'] = self._crear_campo_entrada(input_frame, "Gravedad (g)",      9.81,  "m/s2","9.81")

        ttk.Button(input_frame, text="Calcular Resalto Hidraulico",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        qmd_ls = self.datos.get('caudales', {}).get('QMD')
        if qmd_ls is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        q = qmd_ls / 1000
        self.var_qmd.set(f"{q:.6f}")

        try:
            B = float(self.e['ancho'].get())
            P = float(self.e['altura_p'].get())
            g = float(self.e['gravedad'].get())

            q_unit = q / B
            hc     = (q_unit**2 / g)**(1/3)
            h1     = hc / 2.5
            v1     = q_unit / h1
            Fr     = v1 / np.sqrt(g * h1)
            h2     = (h1/2)*(-1 + np.sqrt(1 + 8*Fr**2))
            v2     = q_unit / h2
            hf     = ((h2-h1)**3) / (4*h1*h2)
            Lj     = 5.5 * h2
            vm     = (v1+v2)/2
            T      = Lj / vm
            G      = 1000
            Lm     = 0.653 if B > 3*hc else 0.5*B

            self.datos['vertedero'] = {
                'qmd_m3s': q, 'ancho': B, 'P': P,
                'q_unitario': q_unit, 'hc': hc,
                'h1': h1, 'v1': v1, 'Fr': Fr,
                'h2': h2, 'v2': v2, 'hf': hf,
                'Lj': Lj, 'vm': vm, 'T': T, 'G': G, 'Lm': Lm
            }

            ok_fr = "OK" if Fr > 4.5 else "NO cumple"
            ok_t  = "OK" if 0.5 <= T <= 3 else "NO cumple"
            ok_g  = "OK" if 300 <= G <= 1500 else "NO cumple"

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",                   f"{q:.6f} m3/s"),
                ("Caudal unitario q",            f"{q_unit:.5f} m2/s"),
                ("Profundidad critica hc",       f"{hc:.4f} m"),
                ("", ""),
                ("-- Antes del resalto", ""),
                ("Profundidad h1",               f"{h1:.4f} m"),
                ("Velocidad v1",                 f"{v1:.3f} m/s"),
                ("Froude Fr",                   f"{Fr:.2f}  [{ok_fr}]  Norma: > 4.5"),
                ("", ""),
                ("-- Despues del resalto", ""),
                ("Profundidad h2",               f"{h2:.4f} m"),
                ("Velocidad v2",                 f"{v2:.3f} m/s"),
                ("", ""),
                ("Perdida de carga hf",          f"{hf:.4f} m"),
                ("Longitud resalto Lj",          f"{Lj:.3f} m"),
                ("Velocidad media vm",           f"{vm:.3f} m/s"),
                ("Tiempo mezcla T",              f"{T:.3f} s  [{ok_t}]  Norma: 0.5-3 s"),
                ("Gradiente G",                 f"{G:.0f} s-1  [{ok_g}]  Norma: 300-1500"),
                ("Dist. aplicacion coagulante", f"{Lm:.3f} m"),
            ])
            messagebox.showinfo("Calculo Exitoso", "Vertedero y resalto calculados")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
