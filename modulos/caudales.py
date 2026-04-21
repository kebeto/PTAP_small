#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo: Caudales de Diseño
Plantas pequeñas - Población fija (sin proyección)
Calcula QMD, QMH y caudales domésticos.
"""

from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabCaudales(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="📊 Caudales")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        input_frame = ttk.LabelFrame(sf, text="Datos de Entrada - Planta Pequeña", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        # Nota informativa
        nota = ttk.Label(input_frame, text="🏘️ Población fija (sin proyección) | Valores del PDF: 750 hab, 180 L/hab·día",
                        font=('Arial', 8, 'italic'), foreground='#666')
        nota.pack(anchor='w', pady=(0,10))

        self.e = {}
        self.e['poblacion']  = self._crear_campo_entrada(input_frame, "Población servida (fija)",    750,   "hab")
        self.e['dotacion']   = self._crear_campo_entrada(input_frame, "Dotación neta",               180,   "L/hab·día")
        self.e['perdidas']   = self._crear_campo_entrada(input_frame, "Pérdidas técnicas",           0.0,   "%/1")
        self.e['otros_usos'] = self._crear_campo_entrada(input_frame, "Caudal otros usos (Qou)",     0.0,   "L/s")
        self.e['k1']         = self._crear_campo_entrada(input_frame, "Factor K₁ (QMD)",             1.3,   "(1.1-1.4)")
        self.e['k2']         = self._crear_campo_entrada(input_frame, "Factor K₂ (QMH)",             1.5,   "(1.3-1.5)")

        ttk.Button(input_frame, text="🔢 Calcular Caudales",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        try:
            pob      = float(self.e['poblacion'].get())
            dot_neta = float(self.e['dotacion'].get())
            perd     = float(self.e['perdidas'].get())
            qou      = float(self.e['otros_usos'].get())
            k1       = float(self.e['k1'].get())
            k2       = float(self.e['k2'].get())

            dot_bruta  = dot_neta / (1 - perd)
            qmd        = (pob * dot_bruta) / 86400        # L/s
            qmd_total  = qmd + qou
            QMD        = qmd_total * k1
            QMH        = qmd_total * k2

            self.datos['caudales'] = {
                'poblacion': pob, 'dotacion_neta': dot_neta,
                'dotacion_bruta': dot_bruta, 'perdidas': perd,
                'qou': qou, 'qmd_domestico': qmd,
                'qmd_total': qmd_total, 'QMD': QMD, 'QMH': QMH,
                'k1': k1, 'k2': k2
            }

            self._mostrar_resultados(self.frame_resultados, [
                ("Dotación bruta",              f"{dot_bruta:.2f} L/hab·día"),
                ("Qmd (doméstico)",             f"{qmd:.4f} L/s"),
                ("Qmd + Qou",                   f"{qmd_total:.4f} L/s"),
                (f"QMD (K₁ = {k1})",           f"{QMD:.4f} L/s = {QMD/1000:.6f} m³/s"),
                (f"QMH (K₂ = {k2})",           f"{QMH:.4f} L/s"),
            ])
            messagebox.showinfo("✓ Cálculo Exitoso", "Caudales calculados correctamente")

        except ValueError as e:
            messagebox.showerror("Error", f"Error en los datos de entrada:\n{e}")
