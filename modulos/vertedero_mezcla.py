#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modulo: Vertedero Rectangular de Cresta Delgada - Mezcla Rapida
Reemplaza la Canaleta Parshall para caudales muy pequeños (< 1 L/s)
donde la Parshall no es constructivamente viable.

Metodo: Q = 1.84 * b * H^(3/2)  (Francis)
Con ajuste de ancho minimo constructivo b_min = 0.05 m
Criterio mezcla: G = 600-1000 s-1, t = 1-3 s
Res. 330/2017, Art. 114
"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class VertederoMezclaTab(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Vertedero Mezcla")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        # Nota explicativa
        nota_frame = ttk.LabelFrame(sf, text="Nota de diseño", padding=8)
        nota_frame.pack(fill='x', padx=10, pady=5)
        ttk.Label(nota_frame,
                  text="Para Q < 1 L/s la Canaleta Parshall NO es constructiva (garganta < 5 mm).\n"
                       "Se usa vertedero rectangular de cresta delgada o caida libre controlada.\n"
                       "El vertedero sirve de aforo Y genera mezcla rapida del coagulante.",
                  font=('Arial', 8, 'italic'), foreground='#555555',
                  wraplength=500, justify='left').pack(anchor='w')

        # QMD automatico
        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "L/s")

        # Seccion 1: vertedero
        grp1 = ttk.LabelFrame(sf, text="1. Vertedero Rectangular (Q = 1.84 * b * H^1.5)", padding=10)
        grp1.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['H_diseño']  = self._crear_campo_entrada(
            grp1, "Carga sobre cresta (H)", 0.05, "m", "0.03 - 0.10 m tipico")
        self.e['b_min']     = self._crear_campo_entrada(
            grp1, "Ancho minimo constructivo (b_min)", 0.05, "m", "min 0.05 m")
        self.e['P_muro']    = self._crear_campo_entrada(
            grp1, "Altura del muro vertedero (P)", 0.15, "m", "0.10 - 0.30 m")

        # Seccion 2: caida libre / mezcla
        grp2 = ttk.LabelFrame(sf, text="2. Caida Libre y Mezcla Rapida", padding=10)
        grp2.pack(fill='x', padx=10, pady=5)

        self.e['h_caida']   = self._crear_campo_entrada(
            grp2, "Altura de caida libre (Dz)", 0.07, "m", "0.05 - 0.10 m")
        self.e['viscosidad']= self._crear_campo_entrada(
            grp2, "Viscosidad cinematica (v)", 1.003e-6, "m2/s", "agua a 20°C")
        self.e['t_mezcla']  = self._crear_campo_entrada(
            grp2, "Tiempo de mezcla (t)", 2.0, "s", "1 - 3 s  Res.330")

        # Seccion 3: dosificacion coagulante
        grp3 = ttk.LabelFrame(sf, text="3. Punto de Dosificacion Coagulante", padding=10)
        grp3.pack(fill='x', padx=10, pady=5)

        self.e['dosis_coag']  = self._crear_campo_entrada(
            grp3, "Dosis coagulante (sulfato aluminio)", 20, "mg/L", "10 - 50 mg/L tipico")
        self.e['conc_coag']   = self._crear_campo_entrada(
            grp3, "Concentracion solucion coagulante", 10, "g/L", "")

        ttk.Button(sf, text="Calcular Vertedero de Mezcla",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    # ------------------------------------------------------------------
    def _calcular(self):
        qmd_ls = self.datos.get('caudales', {}).get('QMD')
        if qmd_ls is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        self.var_qmd.set(f"{qmd_ls:.4f}")

        try:
            Q      = qmd_ls / 1000          # m3/s
            H_d    = float(self.e['H_diseño'].get())
            b_min  = float(self.e['b_min'].get())
            P      = float(self.e['P_muro'].get())
            Dz     = float(self.e['h_caida'].get())
            nu     = float(self.e['viscosidad'].get())
            t_m    = float(self.e['t_mezcla'].get())
            dosis  = float(self.e['dosis_coag'].get())
            c_coag = float(self.e['conc_coag'].get())

            # ── 1. Vertedero: calcular b teorico ──────────────────────
            # Q = 1.84 * b * H^1.5  →  b = Q / (1.84 * H^1.5)
            b_teo = Q / (1.84 * H_d ** 1.5)
            b_teo_mm = b_teo * 1000

            # Verificar constructividad
            if b_teo < b_min:
                # Ancho fijo a b_min, recalcular H
                b_dis = b_min
                H_real = (Q / (1.84 * b_dis)) ** (2/3)
                ajustado = True
            else:
                b_dis  = b_teo
                H_real = H_d
                ajustado = False

            # Carga total aguas arriba
            H_total = H_real + P

            # Velocidad de aproximacion (canal aguas arriba, b_dis x H_total)
            A_aprox = b_dis * H_total
            V_aprox = Q / A_aprox if A_aprox > 0 else 0

            # ── 2. Caida libre y gradiente de mezcla ──────────────────
            # Velocidad de impacto al pie de la caida
            V_caida = np.sqrt(2 * 9.81 * Dz)

            # Energia disipada en la caida (por unidad de peso)
            E_dis = 9810 * Q * Dz    # W (Watts)

            # Volumen de mezcla (zona turbulenta debajo de la caida)
            # Aprox: cilindro de diámetro b_dis y profundidad ~ b_dis
            Vol_mezcla = b_dis * b_dis * b_dis  # m3 (simplificado)
            Vol_mezcla = max(Vol_mezcla, Q * t_m)  # al menos Q*t

            # Gradiente de velocidad G = sqrt(P / (mu * V))
            # mu = rho * nu = 1000 * 1.003e-6 ≈ 1.003e-3 Pa.s
            mu = 1000 * nu
            G = np.sqrt(E_dis / (mu * Vol_mezcla))

            # ── 3. Verificacion numero de Froude en caida ──────────────
            # Profundidad conjugada despues del impacto (aprox)
            h1 = 0.5 * b_dis   # lamina caida (supuesto)
            Fr_caida = V_caida / np.sqrt(9.81 * h1) if h1 > 0 else 0

            # ── 4. Dosificacion coagulante ─────────────────────────────
            # Masa coagulante = dosis [mg/L] * Q [L/s] * 86400 [s/d] / 1e6
            masa_kg_dia  = dosis * (Q * 1000) * 86400 / 1e6
            vol_sol_L_dia= (masa_kg_dia / c_coag) * 1000
            q_dos_L_h    = vol_sol_L_dia / 24

            # ── Guardar ───────────────────────────────────────────────
            self.datos['vertedero_mezcla'] = {
                'qmd_ls': qmd_ls, 'Q_m3s': Q,
                'H_diseño': H_d, 'b_teo': b_teo, 'b_teo_mm': b_teo_mm,
                'b_min': b_min, 'b_dis': b_dis, 'H_real': H_real,
                'ajustado': ajustado, 'P_muro': P, 'H_total': H_total,
                'V_aprox': V_aprox,
                'Dz': Dz, 'V_caida': V_caida, 'E_dis': E_dis,
                'Vol_mezcla': Vol_mezcla, 'G': G, 't_mezcla': t_m,
                'Fr_caida': Fr_caida,
                'dosis_coag': dosis, 'conc_coag': c_coag,
                'masa_kg_dia': masa_kg_dia,
                'vol_sol_L_dia': vol_sol_L_dia,
                'q_dos_L_h': q_dos_L_h,
            }

            ok_G  = "OK" if 600 <= G <= 1000 else ("Bajo - aumentar caida" if G < 600 else "Alto - reducir caida")
            ok_t  = "OK" if 1 <= t_m <= 3 else "NO cumple"
            col_g = "OK" if 600 <= G <= 1000 else "REVISAR"

            filas = [
                ("QMD de diseno",               f"{qmd_ls:.4f} L/s = {Q:.6f} m3/s"),
                ("", ""),
                ("-- VERTEDERO RECTANGULAR", ""),
                ("Ancho teorico b_teo",          f"{b_teo*1000:.2f} mm"),
            ]

            if ajustado:
                filas += [
                    ("AJUSTE: b_teo < b_min",    f"Se fija b = {b_dis*100:.1f} cm (minimo constructivo)"),
                    ("H recalculado",             f"{H_real*100:.2f} cm = {H_real:.4f} m"),
                ]
            else:
                filas += [("Ancho adoptado b_dis",  f"{b_dis*1000:.1f} mm = {b_dis:.4f} m")]

            filas += [
                ("Carga sobre cresta H",         f"{H_real*100:.2f} cm = {H_real:.4f} m"),
                ("Altura muro P",               f"{P*100:.1f} cm"),
                ("Carga total aguas arriba",     f"{H_total*100:.2f} cm"),
                ("Vel. aproximacion",            f"{V_aprox:.4f} m/s"),
                ("", ""),
                ("-- CAIDA LIBRE Y MEZCLA RAPIDA", ""),
                ("Altura de caida Dz",           f"{Dz*100:.1f} cm  Norma: 5-10 cm"),
                ("Velocidad de impacto V_caida", f"{V_caida:.3f} m/s"),
                ("Energia disipada",             f"{E_dis:.4f} W"),
                ("Volumen mezcla",               f"{Vol_mezcla:.6f} m3"),
                ("Gradiente G",                 f"{G:.0f} s-1  [{ok_G}]  Norma: 600-1000 s-1"),
                ("Tiempo mezcla t",             f"{t_m:.1f} s  [{ok_t}]  Norma: 1-3 s"),
                ("Froude caida",                f"{Fr_caida:.2f}"),
                ("", ""),
                ("-- DOSIFICACION COAGULANTE", ""),
                ("Dosis coagulante",            f"{dosis:.1f} mg/L  Norma: 10-50 mg/L"),
                ("Masa diaria",                 f"{masa_kg_dia:.4f} kg/dia"),
                ("Vol. solucion madre",         f"{vol_sol_L_dia:.2f} L/dia"),
                ("Caudal dosificacion",         f"{q_dos_L_h:.3f} L/h"),
                ("Punto aplicacion",            "Justo antes de la caida libre"),
            ]

            self._mostrar_resultados(self.frame_resultados, filas)

            titulo = "Calculo OK" if col_g == "OK" else "Revisar gradiente"
            messagebox.showinfo(titulo,
                f"Vertedero calculado\n"
                f"b = {b_dis*100:.1f} cm  |  H = {H_real*100:.2f} cm\n"
                f"G = {G:.0f} s-1 [{ok_G}]")

        except ValueError as e:
            messagebox.showerror("Error", str(e))
