# Calculadora PTAP - Plantas Pequeñas (< 1000 habitantes)

**Sistema de diseño hidráulico para plantas de tratamiento de agua potable en poblaciones rurales**

Basado en PDF: "Diseño de una PTAP de 2 L/s para 750 habitantes"

## 🎯 Diferencias vs Plantas Grandes

| Aspecto | Grandes | Pequeñas |
|---------|---------|----------|
| Población | Con proyección | **Fija (750 hab)** |
| Caudal | 50-200 L/s | **1-5 L/s** |
| Pre-tratamiento | Opcional | **Aireación obligatoria** |
| Mezcla rápida | Cámara + Vertedero | **Canaleta Parshall** |
| Filtros | 4-8 unidades | **2 filtros** |

## 📊 Módulos

1. **Caudales** - Población fija, dotación 180 L/hab·día
2. **Aireación** - Torre bandejas coque (Fe/Mn)
3. **Canaleta Parshall** - Mezcla + aforador
4. **Floculador** - 3 sectores
5. **Sedimentador** - Alta tasa con placas
6. **Filtro Dual** - Arena + antracita
7. **Desinfección** - Cloración

## 🚀 Uso

```bash
pip install --break-system-packages matplotlib numpy openpyxl reportlab
python3 main.py
```

## 📐 Flujo

1. Caudales (750 hab, 180 L/hab·día) → QMD = 2.02 L/s
2. Aireación → Área 0.79 m², 3 bandejas
3. Parshall → W=2.5cm, Fr≈8.5
4-7. Resto del tren

## 💾 Exportación

- Excel (hojas por módulo)
- PDF (reporte técnico)
- JSON (respaldo)

