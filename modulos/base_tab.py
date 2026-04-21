#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clase base para todos los módulos/tabs.
Proporciona helpers reutilizables de UI.
"""

import tkinter as tk
from tkinter import ttk


class BaseTab:
    """Mixin con utilidades comunes para cada pestaña de cálculo."""

    def _crear_scroll_frame(self, tab):
        canvas = tk.Canvas(tab)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return scrollable_frame

    def _crear_campo_entrada(self, parent, label, default_val, unidad="", norma=""):
        """
        Fila label + Entry + unidad + [norma en gris].
        """
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, padx=5, pady=2)
        ttk.Label(frame, text=label, width=32, anchor='w').pack(side=tk.LEFT)
        entry = ttk.Entry(frame, width=13)
        entry.insert(0, str(default_val))
        entry.pack(side=tk.LEFT, padx=4)
        ttk.Label(frame, text=unidad, width=12, anchor='w').pack(side=tk.LEFT)
        if norma:
            ttk.Label(frame, text=f"Norma: {norma}", foreground='#555555',
                      font=('Arial', 8, 'italic')).pack(side=tk.LEFT, padx=4)
        return entry

    def _crear_campo_lectura(self, parent, label, unidad=""):
        """
        Campo de solo-lectura para valores que vienen de un módulo anterior.
        Devuelve StringVar para poder actualizar con .set()
        """
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, padx=5, pady=2)
        ttk.Label(frame, text=label, width=32, anchor='w').pack(side=tk.LEFT)
        var = tk.StringVar(value="— calcular primero —")
        entry = ttk.Entry(frame, width=13, textvariable=var,
                          state='readonly', foreground='#888888')
        entry.pack(side=tk.LEFT, padx=4)
        ttk.Label(frame, text=unidad, width=12, anchor='w').pack(side=tk.LEFT)
        ttk.Label(frame, text="<- viene de Caudales", foreground='#0066cc',
                  font=('Arial', 8, 'italic')).pack(side=tk.LEFT, padx=4)
        return var

    def _limpiar_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()

    def _mostrar_resultados(self, frame_resultados, resultados):
        """
        Lista de tuplas (label, valor).
        Si label empieza con '--' o '═══' se renderiza como cabecera de seccion.
        Si ambos son '' se pone separador.
        """
        self._limpiar_frame(frame_resultados)
        for label, valor in resultados:
            if not label and not valor:
                ttk.Separator(frame_resultados, orient='horizontal').pack(
                    fill='x', pady=3)
                continue
            if label.startswith('--') or label.startswith('═══'):
                ttk.Label(frame_resultados, text=label.replace('--','').replace('═══','').strip(),
                          font=('Arial', 9, 'bold'),
                          foreground='#366092').pack(anchor='w', pady=(6, 2))
                continue
            row = ttk.Frame(frame_resultados)
            row.pack(fill=tk.X, pady=1)
            ttk.Label(row, text=label, width=32, anchor='w',
                      font=('Arial', 9)).pack(side=tk.LEFT)
            ttk.Label(row, text=valor, anchor='e',
                      font=('Arial', 9, 'bold'),
                      foreground='#0066cc').pack(side=tk.RIGHT)
    
    def badge(self, cumple, rango=""):
        """
        Genera un badge de cumplimiento/no cumplimiento
        Args:
            cumple: boolean si cumple o no
            rango: string opcional con el rango esperado
        Returns:
            string formateado con ✓ o ✗
        """
        if cumple:
            return f"✓ Cumple" + (f" ({rango})" if rango else "")
        else:
            return f"✗ No cumple" + (f" ({rango})" if rango else "")
    
    def crear_campo(self, parent, label, var_name, default_val, unidad="", tooltip=""):
        """
        Método alternativo de creación de campo (compatible con nuevos módulos)
        """
        return self._crear_campo_entrada(parent, label, default_val, unidad, tooltip)
    
    def mostrar_resultados(self, resultados):
        """
        Método alternativo de mostrar resultados (compatible con nuevos módulos)
        """
        if hasattr(self, 'frame_resultados'):
            self._mostrar_resultados(self.frame_resultados, resultados)
