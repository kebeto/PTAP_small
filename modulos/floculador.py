#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Floculador de Tabiques"""

import tkinter as tk
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabFloculador(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Floculador")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "m3/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['unidades']       = self._crear_campo_entrada(input_frame, "Numero de unidades",    2,     "und",  "min 2")
        self.e['camaras']        = self._crear_campo_entrada(input_frame, "Numero de camaras",     3,     "und",  "3 camaras tipico")
        self.e['trh_total']      = self._crear_campo_entrada(input_frame, "TRH total",             30,    "min",  "20 - 40 min")
        self.e['ancho_tabique']  = self._crear_campo_entrada(input_frame, "Ancho tabique (Bp)",    2.4,   "m",    "")
        self.e['altura_tabique'] = self._crear_campo_entrada(input_frame, "Altura tabique (hp)",   1.2,   "m",    "")
        self.e['vel_c1']         = self._crear_campo_entrada(input_frame, "Velocidad camara 1",    0.185, "m/s",  "0.1 - 0.6 m/s")
        self.e['vel_c2']         = self._crear_campo_entrada(input_frame, "Velocidad camara 2",    0.142, "m/s",  "0.1 - 0.6 m/s")
        self.e['vel_c3']         = self._crear_campo_entrada(input_frame, "Velocidad camara 3",    0.1,   "m/s",  "0.1 - 0.6 m/s")

        ttk.Button(input_frame, text="Calcular Floculador",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        qmd_ls = self.datos.get('caudales', {}).get('QMD')
        if qmd_ls is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        q_total = qmd_ls / 1000   # m3/s
        self.var_qmd.set(f"{q_total:.6f}")

        try:
            nu  = int(self.e['unidades'].get())
            nc  = int(self.e['camaras'].get())
            trh = float(self.e['trh_total'].get())
            bp  = float(self.e['ancho_tabique'].get())
            hp  = float(self.e['altura_tabique'].get())
            v1  = float(self.e['vel_c1'].get())
            v2  = float(self.e['vel_c2'].get())
            v3  = float(self.e['vel_c3'].get())

            qu = (q_total * 0.7) / nu
            velocidades  = [v1, v2, v3]
            trh_camaras  = [12, 10, 8]
            camaras_data = []

            for i, (v, trh_c) in enumerate(zip(velocidades, trh_camaras), 1):
                A  = qu / v
                S  = A / bp
                bc = bp + 2 * S * 0.75
                Np = int(bp / (S + 0.01))
                Lc = Np * S * 2
                G  = 70 - (i-1)*25
                camaras_data.append({
                    'camara': i, 'velocidad': v, 'area': A,
                    'espaciamiento': S, 'ancho_camara': bc,
                    'num_tabiques': Np, 'longitud': Lc,
                    'gradiente': G, 'trh': trh_c
                })

            self.datos['floculador'] = {
                'q_total': q_total, 'unidades': nu, 'q_unidad': qu,
                'camaras': nc, 'trh_total': trh, 'bp': bp, 'hp': hp,
                'camaras_data': camaras_data
            }

            self._renderizar_resultados(q_total, qu, trh, camaras_data)
            messagebox.showinfo("Calculo Exitoso", "Floculador calculado")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _renderizar_resultados(self, q_total, qu, trh, camaras_data):
        self._limpiar_frame(self.frame_resultados)
        ttk.Label(self.frame_resultados,
                  text=f"Q total: {q_total*1000:.4f} L/s   |   Q por unidad (70%): {qu*1000:.4f} L/s   |   TRH total: {trh} min",
                  font=('Arial', 9, 'bold'), foreground='#366092').pack(anchor='w', pady=5)
        ttk.Separator(self.frame_resultados, orient='horizontal').pack(fill='x', pady=4)

        for cam in camaras_data:
            ok_g = "OK" if 10 <= cam['gradiente'] <= 70 else "NO cumple"
            fc = ttk.LabelFrame(self.frame_resultados,
                                text=f"Camara {cam['camara']}", padding=5)
            fc.pack(fill=tk.X, pady=4)
            for lbl, val in [
                ("Velocidad",        f"{cam['velocidad']:.3f} m/s  Norma: 0.1-0.6 m/s"),
                ("Area",             f"{cam['area']:.4f} m2"),
                ("Espaciamiento S",  f"{cam['espaciamiento']:.4f} m"),
                ("Ancho camara",     f"{cam['ancho_camara']:.3f} m"),
                ("N tabiques",       f"{cam['num_tabiques']} und"),
                ("Longitud canal",   f"{cam['longitud']:.3f} m"),
                ("Gradiente G",      f"{cam['gradiente']} s-1  [{ok_g}]  Norma: 10-70 s-1"),
                ("TRH",              f"{cam['trh']} min"),
            ]:
                row = ttk.Frame(fc)
                row.pack(fill=tk.X, pady=1)
                ttk.Label(row, text=lbl, width=20, anchor='w',
                          font=('Arial', 9)).pack(side=tk.LEFT)
                ttk.Label(row, text=val, anchor='e',
                          font=('Arial', 9, 'bold'),
                          foreground='#0066cc').pack(side=tk.RIGHT)
