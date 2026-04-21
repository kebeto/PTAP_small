#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Módulo: Camara de Aquietamiento"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabCamara(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="🏗️ Camara Aquiet.")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        # -- QMD desde caudales --
        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "L/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['trh']         = self._crear_campo_entrada(input_frame, "Tiempo de retencion (TRH)", 10,   "s",    "10 - 30 s")
        self.e['vel_asc']     = self._crear_campo_entrada(input_frame, "Velocidad ascensional",     0.2,  "m/s",  "0.2 - 0.6 m/s")
        self.e['borde_libre'] = self._crear_campo_entrada(input_frame, "Borde libre",               0.35, "m",    "0.3 - 0.4 m")
        self.e['coef_c']      = self._crear_campo_entrada(input_frame, "Coeficiente C (vertedero)", 0.61, "",     "0.61")

        ttk.Button(input_frame, text="Calcular Camara",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        # Tomar QMD calculado
        qmd_calc = self.datos.get('caudales', {}).get('QMD')
        if qmd_calc is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales en la pestana Caudales.")
            return
        self.var_qmd.set(f"{qmd_calc:.4f}")

        try:
            qmd_ls = qmd_calc
            trh    = float(self.e['trh'].get())
            va     = float(self.e['vel_asc'].get())
            bl     = float(self.e['borde_libre'].get())
            c      = float(self.e['coef_c'].get())

            q    = qmd_ls / 1000
            vol  = q * trh
            area = q / va
            H    = vol / area
            H_total = H + bl
            L    = np.sqrt(area)
            vel_verif = q / area
            h_vertedero = 0.17
            L_vertedero = q / (c * 1.84 * h_vertedero ** 1.5)

            self.datos['camara'] = {
                'qmd': qmd_ls, 'trh': trh, 'vel_ascensional': va,
                'borde_libre': bl, 'volumen': vol, 'area': area,
                'altura_H': H, 'altura_total': H_total,
                'lado_L': L, 'vel_verificacion': vel_verif,
                'h_vertedero': h_vertedero, 'L_vertedero': L_vertedero
            }

            ok_h = "OK" if 1 <= H <= 2 else "NO cumple"
            ok_v = "OK" if 0.2 <= vel_verif <= 0.6 else "NO cumple"

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",               f"{qmd_ls:.4f} L/s"),
                ("", ""),
                ("Volumen camara",           f"{vol:.4f} m3"),
                ("Area de aquietamiento",    f"{area:.4f} m2"),
                ("Altura H",                f"{H:.3f} m  [{ok_h}]  Norma: 1-2 m"),
                ("Altura total (con BL)",    f"{H_total:.3f} m"),
                ("Lado L",                  f"{L:.4f} m"),
                ("Velocidad ascensional",   f"{vel_verif:.3f} m/s  [{ok_v}]  Norma: 0.2-0.6 m/s"),
                ("", ""),
                ("-- Vertedero entrada canal", ""),
                ("Longitud vertedero",       f"{L_vertedero:.4f} m"),
                ("Altura h",                f"{h_vertedero:.3f} m"),
            ])
            messagebox.showinfo("Calculo Exitoso", "Camara de aquietamiento calculada")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
