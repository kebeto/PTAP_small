#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Exportacion de resultados: JSON, Excel, PDF.
Maneja modulos simples (dict) y bombas (lista de sistemas).
"""

import json
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


# Modulos simples (dict) — en orden del tren de tratamiento
MODULOS = {
    'caudales':         'Caudales de Diseno',
    'aireacion':        'Aireacion',
    'vertedero_mezcla': 'Vertedero Mezcla Rapida',
    'floculador':       'Floculador de Tabiques',
    'sedimentador':     'Sedimentador de Alta Tasa',
    'filtro':           'Filtro Dual',
    'desinfeccion':     'Sistema de Desinfeccion',
}

COLOR_HDR  = '2E75B6'
COLOR_ALT  = 'EBF1F8'
COLOR_BOM  = '1F4E79'   # azul oscuro para encabezados de bombas


class Exportador:
    def __init__(self, parent, datos):
        self.datos = datos
        self._construir(parent)

    def _construir(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(frame, text="Exportar:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        if EXCEL_AVAILABLE:
            ttk.Button(frame, text="Exportar Excel",
                       command=self._exportar_excel).pack(side=tk.LEFT, padx=2)
        if PDF_AVAILABLE:
            ttk.Button(frame, text="Exportar PDF",
                       command=self._exportar_pdf).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Exportar JSON",
                   command=self._exportar_json).pack(side=tk.LEFT, padx=2)

    # ── helpers ───────────────────────────────────────────────────────────────

    def _pedir_ruta(self, ext, tipos):
        return filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=tipos + [("Todos", "*.*")])

    def _filas_dict(self, d):
        """Convierte un dict plano a lista de (param, valor), omite sub-dicts y listas."""
        filas = []
        for k, v in d.items():
            if isinstance(v, (dict, list)):
                continue
            nombre = k.replace('_', ' ').title()
            valor  = f"{v:.4f}" if isinstance(v, float) else str(v)
            filas.append((nombre, valor))
        return filas

    def _filas_bomba(self, s):
        """Extrae filas del resultado de un sistema de bombeo."""
        r = s.get('resultado', {})
        if not r:
            return []
        filas = [
            ("Nombre",              s.get('nombre', '')),
            ("Tipo",                s.get('tipo', '')),
            ("Caudal Q",            f"{r.get('Q_ls',0):.4f} L/s"),
            ("Velocidad tuberia",   f"{r.get('V_t',0):.3f} m/s"),
            ("Diametro",            f"{r.get('D_mm',0):.0f} mm"),
            ("C Hazen-Williams",    f"{r.get('C_HW',0)}"),
            ("He  altura estatica", f"{r.get('He',0):.2f} m"),
            ("Hf  friccion",        f"{r.get('Hf',0):.4f} m"),
            ("Hl  locales",         f"{r.get('Hl',0):.4f} m"),
            ("Hp  presion req.",    f"{r.get('Hp',0):.2f} m"),
            ("HDT total",           f"{r.get('HDT',0):.3f} m"),
            ("P calculada",         f"{r.get('P_hp',0):.4f} HP"),
            ("P comercial (+20%)",  f"{r.get('hp_comercial',0):.2f} HP"),
            ("P electrica",         f"{r.get('P_kw',0):.4f} kW"),
            ("Eficiencia eta",      f"{r.get('eta',0):.2f}"),
        ]
        # Seleccion catalogo
        sel   = r.get('seleccion', {})
        bomba = sel.get('bomba')
        filas.append(("Tipo sugerido", sel.get('tipo_sugerido', '-')))
        if bomba:
            filas += [
                ("Modelo catalogo",     bomba.get('modelo', '-')),
                ("Q nominal catalogo",  f"{bomba.get('Q',0)} L/s"),
                ("H nominal catalogo",  f"{bomba.get('H',0)} m"),
                ("HP catalogo",         f"{bomba.get('hp',0)} HP"),
                ("Margen Q",            f"{bomba.get('Q',0)-r.get('Q_ls',0):.3f} L/s"),
                ("Margen H",            f"{bomba.get('H',0)-r.get('HDT',0):.2f} m"),
            ]
        else:
            filas.append(("Modelo catalogo", "Sin coincidencia — revisar diseno"))
        return filas

    # ── JSON ──────────────────────────────────────────────────────────────────

    def _exportar_json(self):
        ruta = self._pedir_ruta(".json", [("JSON", "*.json")])
        if not ruta:
            return
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(self.datos, f, indent=2, ensure_ascii=False)
        messagebox.showinfo("Exportado", f"JSON guardado en:\n{ruta}")

    # ── EXCEL ─────────────────────────────────────────────────────────────────

    def _exportar_excel(self):
        if not EXCEL_AVAILABLE:
            messagebox.showerror("Error", "Instala openpyxl: pip install openpyxl")
            return
        ruta = self._pedir_ruta(".xlsx", [("Excel", "*.xlsx")])
        if not ruta:
            return

        wb      = Workbook()
        primera = True

        hdr_font  = Font(bold=True, color="FFFFFF", size=11)
        hdr_fill  = PatternFill(start_color=COLOR_HDR, end_color=COLOR_HDR, fill_type="solid")
        bom_fill  = PatternFill(start_color=COLOR_BOM, end_color=COLOR_BOM, fill_type="solid")
        alt_fill  = PatternFill(start_color=COLOR_ALT, end_color=COLOR_ALT, fill_type="solid")
        cen       = Alignment(horizontal="center", vertical="center")

        def _escribir_hoja(ws, titulo, filas, fill=hdr_fill):
            ws['A1'] = titulo.upper()
            ws['A1'].font = hdr_font
            ws['A1'].fill = fill
            ws['A1'].alignment = cen
            ws.merge_cells('A1:B1')
            ws.column_dimensions['A'].width = 38
            ws.column_dimensions['B'].width = 28
            for i, (param, valor) in enumerate(filas, start=3):
                ws.cell(i, 1, value=param)
                ws.cell(i, 2, value=valor)
                if i % 2 == 0:
                    ws.cell(i, 1).fill = alt_fill
                    ws.cell(i, 2).fill = alt_fill

        # ── Modulos simples ───────────────────────────────────────────
        for clave, nombre in MODULOS.items():
            filas = self._filas_dict(self.datos.get(clave, {}))
            if not filas:
                continue
            ws = wb.active if primera else wb.create_sheet()
            primera = False
            ws.title = nombre[:31]
            _escribir_hoja(ws, nombre, filas)

        # ── Bombas: una hoja por sistema ──────────────────────────────
        bombas = self.datos.get('bombas', [])
        for s in bombas:
            filas = self._filas_bomba(s)
            if not filas:
                continue
            ws = wb.active if primera else wb.create_sheet()
            primera = False
            nombre_hoja = f"Bomba {s.get('nombre','')}"[:31]
            ws.title = nombre_hoja
            _escribir_hoja(ws, s.get('nombre', 'Sistema de Bombeo'), filas, fill=bom_fill)

        if primera:
            wb.active.title = "Sin datos"

        wb.save(ruta)
        n_bombas = sum(1 for b in bombas if b.get('resultado'))
        messagebox.showinfo("Exportado",
            f"Excel generado en:\n{ruta}\n"
            f"({len(MODULOS)} modulos + {n_bombas} sistema(s) de bombeo)")

    # ── PDF ───────────────────────────────────────────────────────────────────

    def _exportar_pdf(self):
        if not PDF_AVAILABLE:
            messagebox.showerror("Error", "Instala reportlab: pip install reportlab")
            return
        ruta = self._pedir_ruta(".pdf", [("PDF", "*.pdf")])
        if not ruta:
            return

        doc    = SimpleDocTemplate(ruta, pagesize=letter,
                                   topMargin=0.75*inch, bottomMargin=0.75*inch)
        styles = getSampleStyleSheet()
        story  = []

        titulo_style = ParagraphStyle('Titulo',
            parent=styles['Heading1'], fontSize=16,
            textColor=colors.HexColor('#' + COLOR_HDR),
            spaceAfter=16, alignment=1)
        seccion_style = ParagraphStyle('Seccion',
            parent=styles['Heading2'], fontSize=12,
            textColor=colors.HexColor('#' + COLOR_HDR),
            spaceBefore=12, spaceAfter=6)
        bomba_style = ParagraphStyle('Bomba',
            parent=styles['Heading2'], fontSize=12,
            textColor=colors.HexColor('#' + COLOR_BOM),
            spaceBefore=12, spaceAfter=6)

        story.append(Paragraph("PLANTA DE POTABILIZACION", titulo_style))
        story.append(Paragraph(
            f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            styles['Normal']))
        story.append(Spacer(1, 14))

        def _tabla_pdf(filas, color_hdr):
            data = [['Parametro', 'Valor']] + list(filas)
            t = Table(data, colWidths=[3.8*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND',    (0,0), (-1,0), colors.HexColor('#'+color_hdr)),
                ('TEXTCOLOR',     (0,0), (-1,0), colors.whitesmoke),
                ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE',      (0,0), (-1,0), 10),
                ('ALIGN',         (0,0), (-1,-1), 'CENTER'),
                ('BOTTOMPADDING', (0,0), (-1,0), 8),
                ('ROWBACKGROUNDS',(0,1), (-1,-1),
                 [colors.white, colors.HexColor('#'+COLOR_ALT)]),
                ('GRID',          (0,0), (-1,-1), 0.5, colors.grey),
                ('FONTSIZE',      (0,1), (-1,-1), 9),
            ]))
            return t

        # Modulos simples
        for clave, nombre in MODULOS.items():
            filas = self._filas_dict(self.datos.get(clave, {}))
            if not filas:
                continue
            story.append(Paragraph(nombre.upper(), seccion_style))
            story.append(_tabla_pdf(filas, COLOR_HDR))
            story.append(Spacer(1, 10))

        # Bombas
        bombas = self.datos.get('bombas', [])
        calculadas = [b for b in bombas if b.get('resultado')]
        if calculadas:
            story.append(PageBreak())
            story.append(Paragraph("SISTEMAS DE BOMBEO", titulo_style))
            story.append(Spacer(1, 8))
            for s in calculadas:
                filas = self._filas_bomba(s)
                if not filas:
                    continue
                story.append(Paragraph(
                    f"Sistema: {s.get('nombre','')}  —  {s.get('tipo','')}",
                    bomba_style))
                story.append(_tabla_pdf(filas, COLOR_BOM))
                story.append(Spacer(1, 12))

        doc.build(story)
        messagebox.showinfo("Exportado",
            f"PDF generado en:\n{ruta}\n"
            f"({len(MODULOS)} modulos + {len(calculadas)} sistema(s) de bombeo)")
