#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clase principal de la aplicacion.
Planta de Potabilizacion - Plantas Pequenas (< 1000 hab)
"""

import tkinter as tk
from tkinter import ttk

from modulos.caudales import TabCaudales
from modulos.aireacion import AireacionTab
from modulos.vertedero_mezcla import VertederoMezclaTab   # reemplaza Parshall
from modulos.floculador import TabFloculador
from modulos.sedimentador import TabSedimentador
from modulos.filtro import TabFiltro
from modulos.desinfeccion import TabDesinfeccion
from modulos.bombas import BombasTab
from visualizacion.graficos import PanelVisualizacion
from exportacion.exportador import Exportador


class CalculadoraPotabilizacion:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora PTAP - Plantas Pequenas (< 1000 hab)")
        self.root.geometry("1400x900")

        self.datos = {
            'caudales': {},
            'aireacion': {},
            'vertedero_mezcla': {},
            'floculador': {},
            'sedimentador': {},
            'filtro': {},
            'desinfeccion': {},
            'bombas': [],
        }

        self._crear_interfaz()

    def _crear_interfaz(self):
        main_frame = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        left_panel = ttk.Frame(main_frame)
        main_frame.add(left_panel, weight=2)

        right_panel = ttk.Frame(main_frame)
        main_frame.add(right_panel, weight=1)

        self.notebook = ttk.Notebook(left_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tren de tratamiento:
        # 1. Caudales → 2. Aireacion → 3. Vertedero Mezcla → 4. Floculador
        # → 5. Sedimentador → 6. Filtro → 7. Desinfeccion → 8. Bombas
        self.tab_caudales        = TabCaudales(self.notebook, self.datos)
        self.tab_aireacion       = AireacionTab(self.notebook, self.datos)
        self.tab_vertedero_mezcla= VertederoMezclaTab(self.notebook, self.datos)
        self.tab_floculador      = TabFloculador(self.notebook, self.datos)
        self.tab_sedimentador    = TabSedimentador(self.notebook, self.datos)
        self.tab_filtro          = TabFiltro(self.notebook, self.datos)
        self.tab_desinfeccion    = TabDesinfeccion(self.notebook, self.datos)
        self.tab_bombas          = BombasTab(self.notebook, self.datos)

        self.panel_viz  = PanelVisualizacion(right_panel, self.datos)
        self.exportador = Exportador(left_panel, self.datos)
