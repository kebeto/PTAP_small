#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Panel de Visualizacion - Bosquejos tecnicos por modulo
Keys sincronizadas con: caudales, aireacion, vertedero_mezcla,
floculador, sedimentador, filtro, desinfeccion, bombas
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Arc, FancyBboxPatch
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

# ── Paleta ─────────────────────────────────────────────────────────────────
AZUL   = '#2E75B6'; AZUL_C  = '#BDD7EE'
VERDE  = '#2ECC71'; VERDE_C = '#C8F7DC'
ROJO   = '#E74C3C'
NARANJA= '#F39C12'
MORADO = '#9B59B6'
GRIS   = '#95A5A6'; GRIS_C  = '#ECF0F1'
OSCURO = '#2C3E50'; BLANCO  = '#FFFFFF'
CAFE   = '#8B6914'; CAFE_C  = '#D4A853'
ARENA  = '#F5CBA7'; AGUA    = '#AED6F1'


# ── Helpers ────────────────────────────────────────────────────────────────
def _estilo(ax, titulo, color=AZUL):
    ax.set_facecolor('#F8FBFF')
    for sp in ['top','right']: ax.spines[sp].set_visible(False)
    for sp in ['left','bottom']: ax.spines[sp].set_color('#CCCCCC')
    ax.set_title(titulo, fontsize=9, fontweight='bold', color=color, pad=6)

def _flecha(ax, x0,y0,x1,y1, color=AZUL, lw=1.5):
    ax.annotate('', xy=(x1,y1), xytext=(x0,y0),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw))

def _txt(ax, x, y, s, color=OSCURO, fs=7.5, bold=False, ha='center', va='center'):
    ax.text(x, y, s, ha=ha, va=va, fontsize=fs,
            fontweight='bold' if bold else 'normal', color=color)

def _rect(ax, x, y, w, h, fc, ec=OSCURO, lw=1.2, alpha=1.0, zorder=2):
    ax.add_patch(mpatches.Rectangle((x,y), w, h,
        facecolor=fc, edgecolor=ec, linewidth=lw, alpha=alpha, zorder=zorder))

def _placeholder(fig, msg='Calcula este modulo\npara ver el bosquejo'):
    ax = fig.add_subplot(111)
    ax.text(0.5, 0.5, msg, ha='center', va='center', fontsize=11,
            color='#AAAAAA', transform=ax.transAxes, style='italic')
    ax.axis('off')


# ══════════════════════════════════════════════════════════════════════════════
class PanelVisualizacion:
    def __init__(self, parent, datos):
        self.datos = datos
        self._construir(parent)

    # ------------------------------------------------------------------
    def _construir(self, parent):
        vis = ttk.LabelFrame(parent, text="Visualizacion - Bosquejos", padding=6)
        vis.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.nb = ttk.Notebook(vis)
        self.nb.pack(fill=tk.BOTH, expand=True)

        bf = ttk.Frame(vis)
        bf.pack(fill=tk.X, pady=4)
        ttk.Button(bf, text="Actualizar Bosquejos",
                   command=self.actualizar).pack(side=tk.LEFT, padx=2)
        ttk.Button(bf, text="Guardar Pestana Actual",
                   command=self.guardar).pack(side=tk.LEFT, padx=2)

        # ── specs: (key_datos, label_tab, funcion_dibujo) ──────────────
        self._specs = [
            ('caudales',        'Caudales',        self._d_caudales),
            ('aireacion',       'Aireacion',        self._d_aireacion),
            ('vertedero_mezcla','Vertedero Mezcla', self._d_vertedero_mezcla),
            ('floculador',      'Floculador',       self._d_floculador),
            ('sedimentador',    'Sedimentador',     self._d_sedimentador),
            ('filtro',          'Filtro Dual',      self._d_filtro),
            ('desinfeccion',    'Desinfeccion',     self._d_desinfeccion),
            ('bombas',          'Bombas',           self._d_bombas),
        ]

        self._figs   = {}
        self._canvas = {}

        for key, label, _ in self._specs:
            frame = ttk.Frame(self.nb)
            self.nb.add(frame, text=label)
            fig = Figure(figsize=(5.6, 6.8), dpi=95)
            fig.patch.set_facecolor('#F8FBFF')
            cv = FigureCanvasTkAgg(fig, master=frame)
            cv.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            self._figs[key]   = fig
            self._canvas[key] = cv

        self._init_placeholders()

    def _init_placeholders(self):
        for key, fig in self._figs.items():
            fig.clear(); _placeholder(fig)
            self._canvas[key].draw()

    # ------------------------------------------------------------------
    def actualizar(self):
        for key, label, fn in self._specs:
            fig = self._figs[key]
            fig.clear()
            d = self.datos.get(key)
            # bombas es lista — verificar que tenga items calculados
            tiene = bool(d) if not isinstance(d, list) else any(b.get('resultado') for b in d)
            if tiene:
                try:
                    fn(fig, d)
                except Exception as e:
                    ax = fig.add_subplot(111)
                    ax.text(0.5, 0.5, f'Error al dibujar:\n{e}',
                            ha='center', va='center', fontsize=9,
                            color=ROJO, transform=ax.transAxes)
                    ax.axis('off')
            else:
                _placeholder(fig)
            try:
                fig.tight_layout(pad=1.2)
            except Exception:
                pass
            self._canvas[key].draw()

    def guardar(self):
        idx = self.nb.index(self.nb.select())
        key = self._specs[idx][0]
        fn  = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG","*.png"),("PDF","*.pdf"),("Todos","*.*")])
        if fn:
            self._figs[key].savefig(fn, dpi=200, bbox_inches='tight')
            messagebox.showinfo("Guardado", f"Imagen guardada en:\n{fn}")

    # ══════════════════════════════════════════════════════════════════
    # BOSQUEJOS
    # ══════════════════════════════════════════════════════════════════

    # 1. CAUDALES -------------------------------------------------------
    def _d_caudales(self, fig, d):
        ax = fig.add_subplot(111)
        labels  = ['Qmd\nDomestico','Qmd+Qou',
                   f'QMD\nK1={d["k1"]}', f'QMH\nK2={d["k2"]}']
        valores = [d['qmd_domestico'], d['qmd_total'], d['QMD'], d['QMH']]
        colores = [AZUL_C, VERDE, AZUL, ROJO]
        bars = ax.bar(labels, valores, color=colores,
                      edgecolor='white', linewidth=1.5, width=0.55, zorder=3)
        for bar, v in zip(bars, valores):
            ax.text(bar.get_x()+bar.get_width()/2,
                    bar.get_height()+max(valores)*0.025,
                    f'{v:.3f} L/s', ha='center', va='bottom',
                    fontsize=8, fontweight='bold', color=OSCURO)
        ax.set_ylabel('Caudal (L/s)', fontsize=8)
        ax.set_ylim(0, max(valores)*1.25)
        ax.grid(axis='y', alpha=0.35, linestyle='--', zorder=0)
        _estilo(ax, f'Caudales  |  Pob={int(d["poblacion"])} hab  |  Dot={d["dotacion_neta"]} L/hab.d')

    # 2. AIREACION ------------------------------------------------------
    def _d_aireacion(self, fig, d):
        ax = fig.add_subplot(111)
        ax.set_xlim(0, 10); ax.set_ylim(0, 9); ax.axis('off')
        _estilo(ax, f'Torre de Aireacion  |  Q={d.get("caudal_ls",0):.3f} L/s')

        # Torre
        ox, oy, tw, th = 3.5, 0.5, 3.0, 7.5
        _rect(ax, ox, oy, tw, th, AZUL_C, AZUL, 2, 0.4)

        # Bandejas
        n_band = d.get('num_bandejas', 4)
        paso   = th / (n_band + 1)
        for i in range(n_band):
            by = oy + (i+1)*paso
            _rect(ax, ox+0.1, by-0.08, tw-0.2, 0.16, CAFE_C, CAFE, 1.5)
            _txt(ax, ox+tw/2, by, f'Bandeja {n_band-i}', CAFE, 7, True)

        # Gotas de agua cayendo
        for xi in [ox+0.6, ox+1.5, ox+2.4]:
            for yi in np.linspace(oy+0.4, oy+th-0.4, 6):
                ax.plot(xi, yi, 'o', color=AGUA, markersize=3, zorder=4)

        # Entrada agua (arriba)
        _flecha(ax, ox+tw/2, oy+th+0.8, ox+tw/2, oy+th+0.05, AZUL, 2)
        _txt(ax, ox+tw/2, oy+th+1.1, 'Agua cruda', AZUL, 8, True)

        # Salida aire (lados)
        for xs, xe in [(ox-1.2, ox-0.05), (ox+tw+0.05, ox+tw+1.2)]:
            _flecha(ax, xs, oy+th*0.5, xe, oy+th*0.5, VERDE, 1.5)
        _txt(ax, ox-1.6, oy+th*0.5+0.3, 'Aire', VERDE, 7.5, True)
        _txt(ax, ox+tw+1.6, oy+th*0.5+0.3, 'Aire', VERDE, 7.5, True)

        # Salida agua (abajo)
        _flecha(ax, ox+tw/2, oy-0.05, ox+tw/2, oy-0.9, AZUL, 2)
        _txt(ax, ox+tw/2, oy-1.1, 'Agua aireada', AZUL, 8, True)

        # Cotas
        h_torre = d.get('altura_torre', th)
        _txt(ax, ox-0.8, oy+th/2,
             f'H={h_torre:.2f}m\n{n_band} bandejas',
             OSCURO, 7.5, True)

        info = (f'Q={d.get("caudal_ls",0):.3f} L/s  |  '
                f'Area={d.get("area_torre",0):.3f} m2  |  '
                f'Carga={d.get("carga_hidraulica",0):.2f} m3/m2.h')
        _txt(ax, 5, 8.7, info, OSCURO, 7.5, True)

    # 3. VERTEDERO MEZCLA RAPIDA ----------------------------------------
    def _d_vertedero_mezcla(self, fig, d):
        ax = fig.add_subplot(111)
        ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis('off')
        b  = d.get('b_dis', 0.05)
        H  = d.get('H_real', 0.01)
        P  = d.get('P_muro', 0.15)
        Dz = d.get('Dz', 0.07)
        G  = d.get('G', 0)
        _estilo(ax, f'Vertedero Mezcla Rapida  |  b={b*100:.1f}cm  |  H={H*100:.2f}cm  |  G={G:.0f}s-1')

        esc = 15.0   # 1 m real = 15 unidades dibujo

        # Canal aguas arriba
        canal_w, canal_h = 3.5, (H+P)*esc
        cx, cy = 1.0, 2.0
        _rect(ax, cx, cy, canal_w, 0.15, CAFE, OSCURO, 1.5)        # fondo
        _rect(ax, cx, cy+0.15, 0.15, canal_h, CAFE, OSCURO, 1.5)   # pared izq
        _rect(ax, cx+canal_w-0.15, cy+0.15, 0.15, canal_h, CAFE, OSCURO, 1.5)  # pared der
        # Agua en canal
        agua_h_can = H*esc
        _rect(ax, cx+0.15, cy+0.15, canal_w-0.3, agua_h_can, AGUA, 'none', 0, 0.8)

        # Muro vertedero
        muro_x = cx + canal_w - 0.15
        _rect(ax, muro_x, cy+0.15, 0.3, P*esc, CAFE_C, OSCURO, 2)
        _txt(ax, muro_x+0.15, cy+0.15+P*esc/2, f'P\n{P*100:.0f}cm', CAFE, 7, True)

        # Cresta del vertedero y lamina
        cresta_y = cy + 0.15 + P*esc
        lamina_x = muro_x + 0.3
        _txt(ax, muro_x-0.5, cresta_y+0.1, f'H={H*100:.2f}cm', AZUL, 7, True)
        ax.annotate('', xy=(muro_x, cresta_y), xytext=(muro_x-1.0, cresta_y),
                    arrowprops=dict(arrowstyle='<->', color=AZUL, lw=1))

        # Nappe (lamina de agua cayendo)
        xs_nappe = np.linspace(lamina_x, lamina_x+0.5, 20)
        ys_nappe = cresta_y - 0.5*(xs_nappe - lamina_x)**2 * 8
        ax.fill_between(xs_nappe, ys_nappe-0.12, ys_nappe,
                        color=AGUA, alpha=0.85, zorder=3)
        ax.plot(xs_nappe, ys_nappe, color=AZUL, linewidth=1.5, zorder=4)

        # Caida libre Dz
        caida_y_ini = cresta_y
        caida_y_fin = cresta_y - Dz*esc
        ax.annotate('', xy=(lamina_x+1.2, caida_y_fin),
                    xytext=(lamina_x+1.2, caida_y_ini),
                    arrowprops=dict(arrowstyle='<->', color=ROJO, lw=1.2))
        _txt(ax, lamina_x+1.8, (caida_y_ini+caida_y_fin)/2,
             f'Dz={Dz*100:.0f}cm', ROJO, 7.5, True)

        # Zona turbulencia / mezcla
        zona_x = lamina_x + 0.1
        zona_y = caida_y_fin - 0.3
        zona_w, zona_h = 2.5, 0.8
        _rect(ax, zona_x, zona_y, zona_w, zona_h, VERDE_C, VERDE, 1.5, 0.6)
        ok_g = 600 <= G <= 1000
        _txt(ax, zona_x+zona_w/2, zona_y+zona_h/2,
             f'Zona mezcla\nG={G:.0f} s-1\n{"OK" if ok_g else "REVISAR"}',
             VERDE if ok_g else ROJO, 7.5, True)

        # Punto dosificacion coagulante (flecha desde arriba)
        dos_x = muro_x - 0.6
        _flecha(ax, dos_x, cresta_y + 1.2, dos_x, cresta_y + 0.15, MORADO, 2)
        ax.add_patch(mpatches.Circle((dos_x, cresta_y+1.4), 0.3,
                     facecolor='#E8DAEF', edgecolor=MORADO, linewidth=1.5, zorder=4))
        _txt(ax, dos_x, cresta_y+1.4, 'Coag.', MORADO, 6.5, True)
        _txt(ax, dos_x-1.2, cresta_y+1.4,
             f'{d.get("dosis_coag",0):.0f}mg/L\n{d.get("masa_kg_dia",0):.3f}kg/d',
             MORADO, 6.5)

        # Canal aguas abajo
        abajo_x = lamina_x
        abajo_w = 3.5
        _rect(ax, abajo_x, cy, abajo_w, 0.15, CAFE, OSCURO, 1.5)
        _rect(ax, abajo_x, cy+0.15, 0.15, (caida_y_fin-cy-0.15), CAFE, OSCURO, 1.5)
        _rect(ax, abajo_x+abajo_w-0.15, cy+0.15, 0.15,
              (caida_y_fin-cy+zona_h), CAFE, OSCURO, 1.5)

        # Flechas flujo
        _flecha(ax, cx-0.8, cy+0.15+agua_h_can/2, cx+0.2, cy+0.15+agua_h_can/2, AZUL, 2)
        _txt(ax, cx-0.5, cy+0.15+agua_h_can/2+0.25, 'Entrada', AZUL, 7.5, True)
        _flecha(ax, abajo_x+abajo_w-0.15, cy+0.3, abajo_x+abajo_w+0.6, cy+0.3, VERDE, 2)
        _txt(ax, abajo_x+abajo_w+0.9, cy+0.6, 'Al\nfloculador', VERDE, 7.5, True)

        # Info
        ajust = ' (AJUSTADO: b_min)' if d.get('ajustado') else ''
        _txt(ax, 6, 8.7,
             f'Q={d.get("Q_m3s",0)*1000:.4f} L/s  |  b={b*100:.1f}cm{ajust}  |  '
             f't_mezcla={d.get("t_mezcla",0):.1f}s',
             OSCURO, 7.5, True)

    # 4. FLOCULADOR -----------------------------------------------------
    def _d_floculador(self, fig, d):
        ax = fig.add_subplot(111)
        ax.set_xlim(0,12); ax.set_ylim(0,10); ax.axis('off')
        _estilo(ax, f'Floculador de Tabiques  |  Q={d.get("q_total",0)*1000:.3f} L/s  |  TRH={d.get("trh_total",0)} min')

        camaras = d.get('camaras_data', [])
        nc = len(camaras)
        if nc == 0: _placeholder(fig, 'Sin datos de camaras'); return

        cam_w = 9.0 / nc
        ox, oy = 1.0, 1.5
        colores = [AZUL_C, VERDE_C, ARENA, '#FAD7A0']

        for i, cam in enumerate(camaras):
            cx = ox + i*cam_w
            G  = cam['gradiente']
            ok_g = 10 <= G <= 70
            col_b = VERDE if ok_g else ROJO
            _rect(ax, cx+0.05, oy, cam_w-0.1, 6.5,
                  colores[i % len(colores)], col_b, 2, 0.7)

            # Tabiques
            n_tab = max(cam.get('num_tabiques', 2), 1)
            tw = (cam_w-0.1)/(n_tab+1)
            for j in range(min(n_tab, 5)):
                tx = cx+0.05+(j+1)*tw
                if j%2==0:
                    _rect(ax, tx-0.05, oy, 0.1, 5.5, OSCURO, 'none', 0, 0.7, 3)
                else:
                    _rect(ax, tx-0.05, oy+1.0, 0.1, 5.5, OSCURO, 'none', 0, 0.7, 3)

            _txt(ax, cx+cam_w/2, oy+7.1, f'Cam {cam["camara"]}', OSCURO, 8, True)
            _txt(ax, cx+cam_w/2, oy+6.7, f'G={G} s-1', col_b, 7.5, True)
            _txt(ax, cx+cam_w/2, oy+6.3, f'v={cam["velocidad"]:.3f}m/s', OSCURO, 7)
            _txt(ax, cx+cam_w/2, oy-0.3, f'TRH={cam["trh"]}min', OSCURO, 7)

        _flecha(ax, 0.1, oy+5.5, ox, oy+5.5, AZUL, 2)
        _txt(ax, 0.5, oy+5.9, 'Entrada', AZUL, 7, True)
        _flecha(ax, ox+9.0, oy+0.5, ox+10.5, oy+0.5, VERDE, 2)
        _txt(ax, ox+10.2, oy+0.9, 'Salida', VERDE, 7, True)
        _txt(ax, 6, 9.5, f'N unidades={d.get("unidades",0)}  |  bp={d.get("bp",0)}m  |  Norma G: 10-70 s-1',
             OSCURO, 7.5, True)

    # 5. SEDIMENTADOR ---------------------------------------------------
    def _d_sedimentador(self, fig, d):
        ax = fig.add_subplot(111)
        ax.set_xlim(0,12); ax.set_ylim(0,9); ax.axis('off')
        _estilo(ax, f'Sedimentador Alta Tasa  |  Ang={d.get("angulo",60)}  |  CHS={d.get("CHS",0):.1f}')

        Ls  = d.get('longitud',2)
        ang = d.get('angulo',60)
        escx= min(7.0/Ls, 1.5)
        W   = Ls*escx; ox,oy = 1.5,1.0; H_sed=5.5

        _rect(ax, ox, oy, W, H_sed, AZUL_C, OSCURO, 2, 0.3)
        _rect(ax, ox, oy, W*0.15, H_sed, '#D6EAF8', 'none', 0, 0.7)
        _txt(ax, ox+W*0.075, oy+H_sed/2, 'Entrada\nagua\nsucia', AZUL, 6.5)

        ang_r = np.deg2rad(ang)
        n_vis = min(d.get('num_placas',4), 8)
        z0    = ox+W*0.2; zw = W*0.6
        paso  = zw/(n_vis+1)
        lp_e  = min(d.get('altura_placa',1.2)*1.2, H_sed*0.75)

        for j in range(n_vis):
            px = z0+(j+1)*paso
            dx = lp_e*np.cos(np.pi/2-ang_r)*0.8
            dy = lp_e*np.sin(np.pi/2-ang_r)
            ax.plot([px-dx/2,px+dx/2],[oy+1+dy/2,oy+1-dy/2+dy],
                    color=OSCURO, linewidth=2, zorder=3)

        for j in range(3):
            px2 = z0+zw/4*(j+1)
            _flecha(ax, px2, oy+0.8, px2, oy+0.1, CAFE, 1.5)

        _rect(ax, ox+W*0.85, oy, W*0.15, H_sed, VERDE_C, 'none', 0, 0.7)
        _txt(ax, ox+W*0.925, oy+H_sed/2, 'Salida\nagua\nclara', VERDE, 6.5)

        tolva = mpatches.Polygon([[ox+W*0.1,oy],[ox+W*0.9,oy],
                                   [ox+W*0.6,oy-0.7],[ox+W*0.4,oy-0.7]],
                                  closed=True, facecolor=CAFE_C,
                                  edgecolor=OSCURO, lw=1.5, alpha=0.8, zorder=2)
        ax.add_patch(tolva)
        _txt(ax, ox+W/2, oy-0.4, 'Tolva lodos', CAFE, 7, True)

        _flecha(ax, ox-1.2, oy+H_sed/2, ox, oy+H_sed/2, AZUL, 2)
        _flecha(ax, ox+W, oy+H_sed*0.85, ox+W+1.0, oy+H_sed*0.85, VERDE, 2)

        ax.annotate('', xy=(ox+W, oy-1.2), xytext=(ox, oy-1.2),
                    arrowprops=dict(arrowstyle='<->', color=OSCURO, lw=1))
        _txt(ax, ox+W/2, oy-1.5, f'Ls={Ls:.3f} m', OSCURO, 7.5, True)

        arc = Arc((ox+W*0.25, oy+0.8), 0.6,0.6, theta1=90-ang, theta2=90,
                  color=NARANJA, lw=1.5)
        ax.add_patch(arc)
        _txt(ax, ox+W*0.25+0.5, oy+1.1, f'{ang}°', NARANJA, 7, True)

        ok_chs = 'OK' if 120<=d.get('CHS',0)<=185 else 'NO CUMPLE'
        col_c  = VERDE if ok_chs=='OK' else ROJO
        _txt(ax, 6, 8.5,
             f'CHS={d.get("CHS",0):.1f} [{ok_chs}]  Re={d.get("Reynolds",0):.0f}  '
             f'M={d.get("num_espacios",0)}  N={d.get("num_placas",0)}',
             col_c, 7.5, True)

    # 6. FILTRO DUAL ----------------------------------------------------
    def _d_filtro(self, fig, d):
        ax = fig.add_subplot(111)
        ax.set_xlim(0,12); ax.set_ylim(0,9); ax.axis('off')
        _estilo(ax, f'Filtro Dual  |  {d.get("num_filtros",0)} filtros  |  '
                     f'{d.get("largo",0):.2f}x{d.get("ancho",0):.2f}m c/u')

        ox,oy = 1.5,0.8; fw=5.0
        la   = d.get('long_arena',0.25)
        lant = d.get('long_antracita',0.45)
        lg   = d.get('long_grava',0.4)
        total= la+lant+lg
        esc  = 3.8/total if total>0 else 1

        h_ant=lant*esc; h_are=la*esc; h_grav=lg*esc

        # Agua encima
        agua_h=0.7
        _rect(ax, ox, oy+h_grav+h_are+h_ant, fw, agua_h, AGUA, AZUL, 1.5, 0.8)
        _txt(ax, ox+fw/2, oy+h_grav+h_are+h_ant+agua_h/2, 'Agua a filtrar', AZUL, 7.5, True)

        # Capas
        for (y0, h, fc, ec, lbl, col_t) in [
            (oy+h_grav+h_are, h_ant, OSCURO, 'none', f'Antracita  {lant}m', BLANCO),
            (oy+h_grav,       h_are, ARENA,  'none', f'Arena      {la}m',   CAFE),
            (oy,              h_grav,GRIS,   'none', f'Grava      {lg}m',   BLANCO),
        ]:
            _rect(ax, ox, y0, fw, h, fc, ec, 0, 0.9)
            _txt(ax, ox+fw/2, y0+h/2, lbl, col_t, 8, True)

        # Drenaje
        _rect(ax, ox, oy-0.22, fw, 0.22, CAFE_C, OSCURO, 1.5)
        _txt(ax, ox+fw/2, oy-0.11, 'Drenaje', OSCURO, 7)

        # Borde
        ax.add_patch(mpatches.FancyBboxPatch(
            (ox-0.12, oy-0.22), fw+0.24, h_grav+h_are+h_ant+agua_h+0.34,
            boxstyle="square,pad=0", linewidth=2.5,
            edgecolor=OSCURO, facecolor='none', zorder=4))

        # Flechas
        H_tot_v = h_grav+h_are+h_ant+agua_h
        _flecha(ax, ox-1.4, oy+H_tot_v+0.25, ox-0.12, oy+H_tot_v+0.25, AZUL, 2)
        _txt(ax, ox-0.9, oy+H_tot_v+0.6, 'Agua sucia', AZUL, 7, True)
        _flecha(ax, ox+fw+0.12, oy-0.1, ox+fw+1.3, oy-0.1, VERDE, 2)
        _txt(ax, ox+fw+1.1, oy+0.22, 'Filtrada', VERDE, 7, True)
        _flecha(ax, ox+fw/2, oy-0.55, ox+fw/2, oy-0.22, ROJO, 1.5)
        _txt(ax, ox+fw/2+1.4, oy-0.45, 'Retrolavado', ROJO, 7)

        # Cotas
        y0 = oy
        for h, lbl, col in [(h_grav,f'{lg}m',GRIS),(h_are,f'{la}m',CAFE),(h_ant,f'{lant}m',OSCURO)]:
            ax.annotate('',xy=(ox+fw+0.4,y0+h),xytext=(ox+fw+0.4,y0),
                        arrowprops=dict(arrowstyle='<->',color=col,lw=1))
            _txt(ax, ox+fw+0.95, y0+h/2, lbl, col, 6.5, True)
            y0+=h

        # Vista planta
        px,py=8.5,3.0; pw,ph=2.5,1.7
        for k in range(min(d.get('num_filtros',4),4)):
            ky=py+k*(ph+0.22)
            _rect(ax, px,ky,pw,ph,AZUL_C,AZUL,1.5,0.6)
            _txt(ax, px+pw/2,ky+ph/2, f'Filtro {k+1}\n{d.get("largo",0):.2f}x{d.get("ancho",0):.2f}m',AZUL,7)
        _txt(ax, px+pw/2,py-0.35,'Vista en planta',OSCURO,7.5,True)

        ok_lecho='OK' if 0.6<=d.get('lecho_total',0)<=0.8 else 'NO CUMPLE'
        _txt(ax, 5,8.6,
             f'Tasa={d.get("tasa_filtr",0)} m3/m2.d  |  Lecho={d.get("lecho_total",0):.2f}m [{ok_lecho}]  |  '
             f'Vlavado={d.get("vel_lavado",0):.3f}m/min',
             OSCURO,7.5,True)

    # 7. DESINFECCION ---------------------------------------------------
    def _d_desinfeccion(self, fig, d):
        ax = fig.add_subplot(111)
        ax.set_xlim(0,12); ax.set_ylim(0,9); ax.axis('off')
        _estilo(ax, f'Desinfeccion  |  Dosis={d.get("dosis",0):.1f}mg/L  |  Masa={d.get("masa_kg_dia",0):.3f}kg/dia')

        # Tanque solucion madre
        _rect(ax, 0.4,4.5,2.0,2.5,'#E8DAEF',MORADO,2)
        _rect(ax, 0.4,4.5,2.0,1.8,'#D2B4DE','none',0,0.7,3)
        _txt(ax, 1.4,6.5,'Tanque\nSolucion\nMadre',MORADO,7.5,True)
        _txt(ax, 1.4,4.8,f'{d.get("conc_solucion",0)} g/L',MORADO,7)
        _txt(ax, 1.4,4.3,f'Vol={d.get("vol_sol_madre",0):.1f}L/dia',MORADO,6.5)

        # Bomba dosificadora
        ax.add_patch(mpatches.Circle((3.5,5.5),0.5,color=NARANJA,zorder=3))
        _txt(ax, 3.5,5.5,'Bomba\ndosif.',BLANCO,6.5,True)
        _txt(ax, 3.5,4.8,f'{d.get("q_dosificacion",0):.1f}L/h',OSCURO,6.5)
        _flecha(ax, 2.4,5.5, 3.0,5.5, MORADO,1.5)
        _flecha(ax, 4.0,5.5, 5.0,5.5, MORADO,1.5)

        ax.annotate('', xy=(5.0,5.2), xytext=(5.0,3.3),
                    arrowprops=dict(arrowstyle='->', color=MORADO, lw=2))
        _txt(ax, 5.4,4.2,'Punto de\naplicacion',MORADO,6.5)

        # Tuberia principal
        _rect(ax, 0,2.7,12,0.6,AZUL_C,AZUL,2,1.0)
        _flecha(ax, 0.5,3.0,11.5,3.0,AZUL,2)
        _txt(ax, 2.5,3.0,'Agua filtrada',AZUL,7.5,True)

        # Tanque contacto
        _rect(ax, 6.5,0.5,3.5,4.0,AGUA,AZUL,2.5,0.5)
        for bx in [7.5,8.2,9.0]:
            _rect(ax, bx,0.5,0.1,3.2,OSCURO,'none',0,0.6,3)
        _txt(ax, 8.25,3.8,'Tanque Contacto',AZUL,7.5,True)
        _txt(ax, 8.25,3.4,f'Vol={d.get("vol_tanque",0):.2f}m3',AZUL,7)
        _txt(ax, 8.25,3.0,f't={d.get("t_corregido",0):.1f}min',AZUL,7)
        _txt(ax, 8.25,2.6,
             f'{d.get("largo_tanque",0):.2f}x{d.get("ancho_tanque",0):.2f}x{d.get("altura_tanque",0)}m',
             AZUL,6.5)

        _flecha(ax, 10.0,3.0,11.5,3.0,VERDE,2)
        _txt(ax, 11.0,3.5,'Agua\ndesinfect.',VERDE,7,True)

        # Panel datos
        _rect(ax, 0.4,0.4,5.5,1.9,GRIS_C,GRIS,1.5,0.8)
        _txt(ax, 3.15,2.0,'Metodo Ct=K  (Res.330/2017 Art.121)',OSCURO,7.5,True)
        _txt(ax, 3.15,1.5,
             f'Demanda={d.get("demanda_cl",0)}mg/L  Residual={d.get("residual_cl",0)}mg/L  Dosis={d.get("dosis",0):.1f}mg/L',
             OSCURO,7)
        _txt(ax, 3.15,1.0,f'Masa cloro={d.get("masa_kg_dia",0):.3f}kg/dia  Q_dosif={d.get("q_dosificacion",0):.1f}L/h',
             ROJO,7.5,True)

        _txt(ax, 6,8.5,
             f'Q={d.get("caudal_ls",0):.4f}L/s  Residual objetivo={d.get("residual_cl",0)}mg/L  Norma:1.0-2.0mg/L',
             OSCURO,7.5,True)

    # 8. BOMBAS ---------------------------------------------------------
    def _d_bombas(self, fig, bombas_lista):
        sistemas = [b for b in bombas_lista if b.get('resultado')]
        n = len(sistemas)
        if n == 0:
            _placeholder(fig, 'Calcula al menos un sistema\nde bombeo para ver el bosquejo')
            return

        # Una fila por sistema
        for i, s in enumerate(sistemas):
            ax = fig.add_subplot(n, 1, i+1)
            self._d_una_bomba(ax, s)

    def _d_una_bomba(self, ax, s):
        r   = s['resultado']
        HDT = r.get('HDT', 0)
        He  = r.get('He', 0)
        Hf  = r.get('Hf', 0)
        Hl  = r.get('Hl', 0)
        Hp  = r.get('Hp', 0)
        Q   = r.get('Q_ls', 0)
        P   = r.get('P_hp', 0)
        Pc  = r.get('hp_comercial', 0)
        V   = r.get('V_t', 0)
        ok_v = 0.5 <= V <= 3.0

        # ── Esquema hidraulico: stack de alturas ──────────────────────
        ax.set_xlim(0, 10); ax.set_ylim(0, 1.0); ax.axis('off')

        # Titulo
        tipo = s.get('tipo','')
        ax.set_title(f'{s["nombre"]}  |  {tipo}  |  Q={Q:.3f}L/s  |  HDT={HDT:.2f}m  |  {Pc}HP comercial',
                     fontsize=8, fontweight='bold', color=AZUL, pad=4)

        # Stacked bar de componentes HDT
        componentes = [
            ('He estat.',He, AZUL),
            ('Hf HW',   Hf, NARANJA),
            ('Hl local', Hl, MORADO),
            ('Hp pres.', Hp, ROJO),
        ]
        x0 = 0.3
        for lbl, val, col in componentes:
            if val <= 0: continue
            w_bar = (val / HDT) * 5.5 if HDT > 0 else 0
            _rect(ax, x0, 0.35, w_bar, 0.3, col, 'white', 1, 0.85)
            if w_bar > 0.3:
                _txt(ax, x0+w_bar/2, 0.5, f'{lbl}\n{val:.2f}m', BLANCO, 6.5, True)
            x0 += w_bar

        # HDT total label
        _txt(ax, 0.3+5.5/2, 0.85, f'HDT = {He:.2f}+{Hf:.3f}+{Hl:.3f}+{Hp:.2f} = {HDT:.3f} m',
             OSCURO, 7.5, True)

        # Velocidad tuberia
        col_v = VERDE if ok_v else ROJO
        _txt(ax, 7.5, 0.72,
             f'V={V:.3f}m/s\n{"OK" if ok_v else "REVISAR"}', col_v, 7.5, True)

        # Potencia
        _txt(ax, 7.5, 0.45,
             f'P calc={P:.3f}HP\nComercial: {Pc}HP', OSCURO, 7.5, True)

        # Icono bomba
        ax.add_patch(mpatches.Circle((9.2, 0.5), 0.22,
                     facecolor=NARANJA, edgecolor=CAFE, lw=1.5, zorder=4))
        _txt(ax, 9.2, 0.5, 'B', BLANCO, 9, True)

        ax.axhline(0.33, xmin=0.03, xmax=0.58, color='#CCCCCC', lw=0.8, linestyle='--')
