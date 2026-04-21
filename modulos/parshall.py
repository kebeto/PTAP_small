#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de Canaleta Parshall - Mezcla Rápida
Para plantas pequeñas (0.3 - 5 L/s)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from .base_tab import BaseTab


class ParshallTab(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="🌊 Canaleta Parshall")
        self._construir(tab)
    
    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)
        
        input_frame = ttk.LabelFrame(sf, text="Canaleta Parshall - Mezcla Rápida + Aforo", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        nota = ttk.Label(input_frame, text="⚡ Dimensiones estándar para Q = 0.3-5 L/s (W=2.5 cm)",
                        font=('Arial', 8, 'italic'), foreground='#666')
        nota.pack(anchor='w', pady=(0,10))
        
        self.e = {}
        self.var_qd = self._crear_campo_lectura(input_frame, "Caudal de diseño (Qd)", "L/s")
        self.e['gravedad'] = self._crear_campo_entrada(input_frame, "Gravedad (g)", 9.81, "m/s²")
        
        ttk.Separator(input_frame, orient='horizontal').pack(fill='x', pady=10)
        ttk.Label(input_frame, text="Dimensiones Estándar (cm):", font=('Arial', 9, 'bold')).pack(anchor='w', pady=5)
        
        self.e['W'] = self._crear_campo_entrada(input_frame, "Ancho garganta (W)", 2.5, "cm")
        self.e['A'] = self._crear_campo_entrada(input_frame, "Long. reducción (A)", 36.3, "cm")
        self.e['E'] = self._crear_campo_entrada(input_frame, "Prof. pared (E)", 22.9, "cm")
        self.e['C'] = self._crear_campo_entrada(input_frame, "Ancho después (C)", 9.3, "cm")
        
        ttk.Button(input_frame, text="🔢 Calcular Canaleta Parshall", command=self._calcular).pack(pady=10)
        
        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)
        
    def _calcular(self):
        try:
            if 'caudales' in self.datos and 'QMD' in self.datos['caudales']:
                qd_ls = self.datos['caudales']['QMD']
                self.var_qd.set(f"{qd_ls:.2f}")
            else:
                messagebox.showwarning("Advertencia", "Calcular primero Caudales")
                return
            
            qd = qd_ls / 1000
            g = float(self.e['gravedad'].get())
            W = float(self.e['W'].get()) / 100
            C = float(self.e['C'].get()) / 100
            
            Bc = C
            q = qd / Bc
            hc = (q**2 / g)**(1/3)
            
            Y1 = 0.013
            V1 = qd / (Bc * Y1)
            Fr1 = V1 / np.sqrt(g * Y1)
            Y2 = (Y1 / 2) * (-1 + np.sqrt(1 + 8 * Fr1**2))
            V2 = qd / (Bc * Y2)
            Lj = 5.5 * (Y2 - Y1)
            LX = 1.4 * Lj
            G_resalto = 948.386
            
            Ha = (qd / 0.0604)**(1/1.58)
            relacion_HaW = Ha / W
            
            cumple_v_garganta = V1 > 2.0
            cumple_v_efluente = V2 >= 0.75
            cumple_fr = not (2.5 <= Fr1 <= 4.5)
            cumple_ha_w = 0.4 <= relacion_HaW <= 0.8
            
            self.datos['parshall'] = {
                'qd_ls': qd_ls, 'qd': qd, 'W': W, 'Bc': Bc, 'q_unitario': q,
                'hc': hc, 'Y1': Y1, 'V1': V1, 'Fr1': Fr1, 'Y2': Y2, 'V2': V2,
                'Lj': Lj, 'LX': LX, 'G_resalto': G_resalto, 'Ha': Ha,
                'relacion_HaW': relacion_HaW, 'cumple_v_garganta': cumple_v_garganta,
                'cumple_v_efluente': cumple_v_efluente, 'cumple_fr': cumple_fr,
                'cumple_ha_w': cumple_ha_w
            }
            
            self._mostrar_resultados(self.frame_resultados, [
                ("--CANALETA PARSHALL", ""),
                ("Caudal diseño", f"{qd_ls:.2f} L/s = {qd:.5f} m³/s"),
                ("Ancho garganta (W)", f"{W*100:.1f} cm"),
                ("Altura aforo (Ha)", f"{Ha*100:.2f} cm"),
                ("Ha/W", f"{relacion_HaW:.2f} {self.badge(cumple_ha_w, '0.4-0.8')}"),
                ("", ""),
                ("--RESALTO HIDRÁULICO", ""),
                ("Prof. crítica (hc)", f"{hc*100:.2f} cm"),
                ("Velocidad (1)", f"{V1:.3f} m/s {self.badge(cumple_v_garganta, '>2.0')}"),
                ("Froude (Fr1)", f"{Fr1:.2f} {self.badge(cumple_fr, 'no oscilante')}"),
                ("Velocidad (2)", f"{V2:.3f} m/s {self.badge(cumple_v_efluente, '≈0.75')}"),
                ("Long. resalto (Lj)", f"{Lj*100:.1f} cm"),
                ("Gradiente (G)", f"{G_resalto:.0f} s⁻¹"),
                ("Función", "Mezcla rápida + aforo"),
            ])
            
            msg = "✓ CUMPLE" if all([cumple_v_garganta, cumple_v_efluente, cumple_fr, cumple_ha_w]) else "⚠️ REVISAR"
            messagebox.showinfo("✓ Éxito", f"Canaleta calculada\nFr={Fr1:.2f}, G={G_resalto:.0f} s⁻¹\n{msg}")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
