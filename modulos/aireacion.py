#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de Aireación - Torre de Bandejas con Coque
Para oxidación de hierro y manganeso en plantas pequeñas
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from .base_tab import BaseTab


class AireacionTab(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="🌬️ Aireación")
        self._construir(tab)
    
    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)
        
        input_frame = ttk.LabelFrame(sf, text="Torre de Aireación - Oxidación Fe/Mn", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        nota = ttk.Label(input_frame, text="⚡ Sistema de bandejas con coque para oxidación de hierro y manganeso",
                        font=('Arial', 8, 'italic'), foreground='#666')
        nota.pack(anchor='w', pady=(0,10))
        
        self.e = {}
        self.var_qmd = self._crear_campo_lectura(input_frame, "Caudal Máximo Diario (QMD)", "m³/día")
        self.e['carga_hidraulica'] = self._crear_campo_entrada(input_frame, "Carga hidráulica (Ch)", 220, "m/día", "220 para Fe 60-70%")
        self.e['num_bandejas'] = self._crear_campo_entrada(input_frame, "Número de bandejas", 3, "und", "3-5")
        self.e['sep_bandejas'] = self._crear_campo_entrada(input_frame, "Separación entre bandejas", 0.30, "m", "0.3-0.75")
        self.e['prof_agua'] = self._crear_campo_entrada(input_frame, "Profundidad agua en bandeja", 0.15, "m", "≈0.15")
        self.e['espesor_coque'] = self._crear_campo_entrada(input_frame, "Espesor lecho de coque", 0.20, "m", "0.15-0.3")
        self.e['diam_coque'] = self._crear_campo_entrada(input_frame, "Tamaño partícula coque", 0.05, "m", "0.05-0.15")
        self.e['diam_orificios'] = self._crear_campo_entrada(input_frame, "Diámetro de orificios", 0.0095, "m", "≈1cm")
        self.e['sep_orificios'] = self._crear_campo_entrada(input_frame, "Separación entre orificios", 0.030, "m", "3cm")
        
        ttk.Button(input_frame, text="🔢 Calcular Torre de Aireación", command=self._calcular).pack(pady=10)
        
        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)
        
    def _calcular(self):
        try:
            if 'caudales' in self.datos and 'QMD' in self.datos['caudales']:
                qmd_ls = self.datos['caudales']['QMD']
                qmd = (qmd_ls * 86400) / 1000
                self.var_qmd.set(f"{qmd:.2f}")
            else:
                messagebox.showwarning("Advertencia", "Calcular primero el módulo de Caudales")
                return
            
            ch = float(self.e['carga_hidraulica'].get())
            nb = int(self.e['num_bandejas'].get())
            sb = float(self.e['sep_bandejas'].get())
            pa = float(self.e['prof_agua'].get())
            ec = float(self.e['espesor_coque'].get())
            dc = float(self.e['diam_coque'].get())
            do = float(self.e['diam_orificios'].get())
            so = float(self.e['sep_orificios'].get())
            
            Ab = qmd / ch
            lado = np.sqrt(Ab)
            no = int(lado / so)
            altura_bandejas = nb * pa
            altura_separaciones = (nb - 1) * sb
            pendiente_cono = 60
            altura_cono = (lado / 2) * np.tan(np.deg2rad(pendiente_cono))
            altura_total = altura_bandejas + altura_separaciones + altura_cono + 0.2
            longitud_fondo = lado * 0.66
            diam_superior = lado * np.sqrt(2)
            diam_inferior = longitud_fondo * np.sqrt(2)
            
            cumple_ch = 150 <= ch <= 250
            cumple_nb = 3 <= nb <= 5
            cumple_sb = 0.3 <= sb <= 0.75
            
            self.datos['aireacion'] = {
                'qmd': qmd, 'carga_hidraulica': ch, 'area_bandejas': Ab,
                'lado_bandeja': lado, 'num_bandejas': nb, 'sep_bandejas': sb,
                'prof_agua': pa, 'espesor_coque': ec, 'diam_coque': dc,
                'diam_orificios': do, 'sep_orificios': so, 'num_orificios_fila': no,
                'altura_bandejas': altura_bandejas, 'altura_separaciones': altura_separaciones,
                'altura_cono': altura_cono, 'altura_total': altura_total,
                'diam_superior': diam_superior, 'diam_inferior': diam_inferior,
                'longitud_fondo': longitud_fondo, 'pendiente_cono': pendiente_cono,
                'cumple_ch': cumple_ch, 'cumple_nb': cumple_nb, 'cumple_sb': cumple_sb
            }
            
            self._mostrar_resultados(self.frame_resultados, [
                ("--TORRE DE AIREACIÓN", ""),
                ("Caudal máximo diario", f"{qmd:.2f} m³/día"),
                ("Carga hidráulica", f"{ch} m/día {self.badge(cumple_ch, '150-250')}"),
                ("Área bandejas", f"{Ab:.4f} m²"),
                ("Lado bandeja", f"{lado:.3f} m"),
                ("N° bandejas", f"{nb} und {self.badge(cumple_nb, '3-5')}"),
                ("Separación bandejas", f"{sb} m {self.badge(cumple_sb, '0.3-0.75')}"),
                ("Altura total torre", f"{altura_total:.3f} m"),
                ("Remoción esperada Fe", "60-70% con Ch=220"),
            ])
            
            messagebox.showinfo("✓ Éxito", f"Torre calculada\nÁrea: {Ab:.3f} m²\nAltura: {altura_total:.2f} m")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
