#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modulo: Sedimentador de Alta Tasa"""

import numpy as np
from tkinter import ttk, messagebox
from .base_tab import BaseTab


class TabSedimentador(BaseTab):
    def __init__(self, notebook, datos):
        self.datos = datos
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Sedimentador")
        self._construir(tab)

    def _construir(self, tab):
        sf = self._crear_scroll_frame(tab)

        info = ttk.LabelFrame(sf, text="Caudal de diseno (desde modulo Caudales)", padding=8)
        info.pack(fill='x', padx=10, pady=5)
        self.var_qmd = self._crear_campo_lectura(info, "QMD", "m3/s")

        input_frame = ttk.LabelFrame(sf, text="Parametros de diseno", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)

        self.e = {}
        self.e['unidades']    = self._crear_campo_entrada(input_frame, "Numero de unidades",              2,    "und",  "min 2")
        self.e['vsc']         = self._crear_campo_entrada(input_frame, "Vel. sedimentacion critica (Vsc)",26,   "cm/h", "15 - 30 cm/h  Res.330 Art.97")
        self.e['angulo']      = self._crear_campo_entrada(input_frame, "Angulo inclinacion placas",       60,   "grados","60 grados tipico")
        self.e['sep_placas']  = self._crear_campo_entrada(input_frame, "Separacion entre placas (e)",    0.06, "m",    "0.05 - 0.10 m")
        self.e['altura_placa']= self._crear_campo_entrada(input_frame, "Altura de placa",                1.2,  "m",    "1.0 - 1.5 m")
        self.e['ancho_placa'] = self._crear_campo_entrada(input_frame, "Ancho de placa",                 2.4,  "m",    "")

        ttk.Button(input_frame, text="Calcular Sedimentador",
                   command=self._calcular).pack(pady=10)

        self.frame_resultados = ttk.LabelFrame(sf, text="Resultados", padding=10)
        self.frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)

    def _calcular(self):
        qmd_ls = self.datos.get('caudales', {}).get('QMD')
        if qmd_ls is None:
            messagebox.showwarning("Falta dato", "Primero calcula los Caudales.")
            return
        q_total = qmd_ls / 1000
        self.var_qmd.set(f"{q_total:.6f}")

        try:
            nu      = int(self.e['unidades'].get())
            vsc_cmh = float(self.e['vsc'].get())
            ang     = float(self.e['angulo'].get())
            e       = float(self.e['sep_placas'].get())
            lp      = float(self.e['altura_placa'].get())
            ap      = float(self.e['ancho_placa'].get())

            qu      = (q_total * 0.7) / nu
            vsc     = vsc_cmh / (100*3600)
            ang_rad = np.deg2rad(ang)

            As  = qu / vsc
            M   = int(As / (ap * e))
            N   = M + 1
            ep  = 0.01
            Ls  = N*(e+ep) + lp*np.sin(ang_rad)
            CHS = (qu / As)*86400
            v0  = qu / (M*e*ap)
            Re  = (v0*e) / 1.003e-6
            td  = (As*lp) / qu / 60

            self.datos['sedimentador'] = {
                'q_total': q_total, 'unidades': nu, 'q_unidad': qu,
                'vsc_cmh': vsc_cmh, 'vsc': vsc, 'angulo': ang,
                'sep_placas': e, 'altura_placa': lp, 'ancho_placa': ap,
                'area_seccional': As, 'num_espacios': M, 'num_placas': N,
                'longitud': Ls, 'CHS': CHS, 'v0': v0,
                'Reynolds': Re, 'tiempo_detencion': td
            }

            ok_chs = "OK" if 120 <= CHS <= 185 else "NO cumple"
            ok_v0  = "OK" if 0.002 <= v0 <= 0.01 else "NO cumple"
            ok_re  = "OK" if Re < 250 else "NO cumple"

            self._mostrar_resultados(self.frame_resultados, [
                ("QMD usado",                   f"{q_total*1000:.4f} L/s"),
                ("Q por unidad (70%)",           f"{qu*1000:.4f} L/s"),
                ("Vsc adoptada",                f"{vsc_cmh} cm/h"),
                ("", ""),
                ("-- Zona de sedimentacion (placas)", ""),
                ("Area seccional As",            f"{As:.3f} m2"),
                ("N espacios M",                f"{M} und"),
                ("N placas N",                  f"{N} und"),
                ("Longitud sedimentador",       f"{Ls:.3f} m"),
                ("CHS",                         f"{CHS:.1f} m3/m2.d  [{ok_chs}]  Norma: 120-185"),
                ("Vel. entre placas v0",         f"{v0*100:.3f} cm/s  [{ok_v0}]  Norma: 0.2-1.0 cm/s"),
                ("Reynolds Re",                 f"{Re:.1f}  [{ok_re}]  Norma: < 250"),
                ("Tiempo detencion",            f"{td:.2f} min"),
            ])
            messagebox.showinfo("Calculo Exitoso", "Sedimentador calculado")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
