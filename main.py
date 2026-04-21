#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculadora de Planta de Potabilización - Alcalá
Punto de entrada principal
"""

import tkinter as tk
from app import CalculadoraPotabilizacion

if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraPotabilizacion(root)
    root.mainloop()
