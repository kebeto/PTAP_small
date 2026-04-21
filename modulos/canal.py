#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Canal de Aproximacion"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabCanal(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Canal Aprox.")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "m3/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['n']          = self._crear_campo_entrada(input_frame, "Coeficiente Manning (n)", 0.017, "",      "0.013-0.017 concreto")
        self.e['pendiente']  = self._crear_campo_entrada(input_frame, "Pendiente (So)",          0.003, "m/m",   "0.01 - 0.5%")
        self.e['borde_libre']= self._crear_campo_entrada(input_frame, "Borde libre",             0.3,   "m",     "0.3 - 0.5 m")

        ttk.Button(input_frame, text="Calcular Canal",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        qmd_m3s = self.datos.get('caudales', {}).get('QMD')
        if qmd_m3s is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        qmd_m3s = qmd_m3s / 1000   # L/s -> m3/s
        self.var_qmd.set(f"{qmd_m3s:.6f}")

        try:
            n  = float(self.e['n'].get())
            So = float(self.e['pendiente'].get())
            bl = float(self.e['borde_libre'].get())

            b = self.datos.get('camara', {}).get('L_vertedero', 0.5)

            h, A = 0.1, 0.1
            for h_t in np.linspace(0.05, 1.0, 200):
                A_t = b * h_t
                P_t = b + 2 * h_t
                Rh  = A_t / P_t
                if abs(A_t * Rh**(2/3) - qmd_m3s * n / So**0.5) < 0.0005:
                    h, A = h_t, A_t
                    break

            v       = qmd_m3s / A
            Lc      = 4.5 * b
            Fr      = v / np.sqrt(9.81 * h)
            H_total = h + bl

            self.datos['canal'] = {
                'qmd_m3s': qmd_m3s, 'n': n, 'pendiente': So, 'borde_libre': bl,
                'ancho_b': b, 'lamina_h': h, 'area': A,
                'velocidad': v, 'longitud': Lc,
                'altura_total': H_total, 'froude': Fr
            }

            ok_v  = "OK" if 0.6 <= v <= 1.4 else "NO cumple"
            ok_fr = "OK" if Fr < 1 else "NO cumple (supercritico)"

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",           f"{qmd_m3s:.6f} m3/s"),
                ("Ancho b (vertedero)", f"{b:.4f} m"),
                ("Lamina de agua h",    f"{h:.4f} m"),
                ("Area",                f"{A:.5f} m2"),
                ("Velocidad",           f"{v:.3f} m/s  [{ok_v}]  Norma: 0.6-1.4 m/s"),
                ("Longitud canal",      f"{Lc:.3f} m"),
                ("Altura total",        f"{H_total:.3f} m"),
                ("Numero Froude",       f"{Fr:.3f}  [{ok_fr}]  Norma: < 1"),
            ])
            messagebox.showinfo("Calculo Exitoso", "Canal de aproximacion calculado")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
