# Document Intelligence vs Docling Processor

Proyecto para comparar la extracción de información de documentos usando **Docling** y **Azure Document Intelligence**. El objetivo es evaluar cuál de los dos procesadores extrae información más legible y clara de documentos escaneados, tablas, imágenes y diferentes tipos de archivos.

## Características

- ✅ Procesamiento con **Docling** (extracción avanzada de documentos)
- ✅ Procesamiento con **Azure Document Intelligence** (servicio cognitivo de Microsoft)
- ✅ Comparación automática de resultados
- ✅ Análisis de legibilidad y claridad
- ✅ Soporte para múltiples formatos: PDF, DOCX, XLSX, PNG, JPG, TIFF
- ✅ Reportes detallados de comparación
- ✅ Métricas de rendimiento y precisión

## Estructura del Proyecto

```
documentIntelligence_docling_processor/
├── config/
│   └── config.py              # Configuración del proyecto
├── processors/
│   ├── docling_processor.py           # Procesador Docling
│   ├── document_intelligence_processor.py  # Procesador Document Intelligence
│   └── result_comparator.py           # Comparador de resultados
├── test_documents/            # Documentos de prueba
├── results/
│   ├── docling/              # Resultados de Docling
│   ├── document_intelligence/ # Resultados de Document Intelligence
│   └── comparisons/          # Comparaciones y reportes
├── main.py                   # Script principal
├── requirements.txt          # Dependencias
├── .env.example             # Ejemplo de variables de entorno
└── README.md               # Este archivo
```

## Instalación

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd documentIntelligence_docling_processor
```

### 2. Crear entorno virtual
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

1. Copia el archivo `.env.example` a `.env`:
```bash
cp .env.example .env
```

2. Edita el archivo `.env` con tus credenciales de Azure:
```env
AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
AZURE_DOCUMENT_INTELLIGENCE_KEY=your-api-key-here
```

### 5. Configurar Azure Document Intelligence

1. Ve al [Portal de Azure](https://portal.azure.com)
2. Crea un recurso "Document Intelligence"
3. Obtén el endpoint y la clave API
4. Configúralos en el archivo `.env`

## Uso

### Procesar un archivo específico
```bash
python main.py --file "ruta/al/documento.pdf"
```

### Procesar todos los archivos en un directorio
```bash
python main.py --dir "ruta/al/directorio"
```

### Procesar documentos de prueba (directorio por defecto)
```bash
python main.py
```

### Usar un modelo específico de Document Intelligence
```bash
python main.py --model "prebuilt-invoice"
```

## Modelos Disponibles de Document Intelligence

- `prebuilt-layout` (por defecto) - Análisis general de layout
- `prebuilt-invoice` - Facturas
- `prebuilt-receipt` - Recibos
- `prebuilt-businessCard` - Tarjetas de presentación
- `prebuilt-document` - Documentos generales

## Formatos Soportados

- **PDF** (.pdf)
- **Word** (.docx)
- **Excel** (.xlsx)
- **Imágenes** (.png, .jpg, .jpeg, .tiff)

## Resultados

El sistema genera tres tipos de archivos de resultado:

### 1. Resultados de Docling
- Ubicación: `results/docling/`
- Contiene: Texto extraído, tablas, imágenes, metadata
- Formato: JSON

### 2. Resultados de Document Intelligence
- Ubicación: `results/document_intelligence/`
- Contiene: Texto, tablas, pares clave-valor, párrafos, scores de confianza
- Formato: JSON

### 3. Comparaciones
- Ubicación: `results/comparisons/`
- Contiene: Análisis comparativo, métricas de similitud, recomendaciones
- Formato: JSON

## Métricas de Evaluación

### Calidad de Texto
- Similitud entre extracciones
- Legibilidad del texto
- Preservación de estructura
- Ratio de caracteres especiales

### Extracción de Tablas
- Número de tablas detectadas
- Estructura de celdas
- Datos extraídos

### Extracción de Imágenes
- Número de imágenes detectadas
- Información de posicionamiento
- Descripciones/captions

### Rendimiento
- Tiempo de procesamiento
- Tasa de éxito
- Scores de confianza (Document Intelligence)

## Ejemplo de Salida

```
🚀 INICIANDO PROCESAMIENTO DE 3 DOCUMENTOS
================================================================================

[1/3] Procesando documento...
============================================================
Procesando: invoice_sample.pdf
============================================================

1. Procesando con Docling...
   ✓ Éxito - Tiempo: 2.34s
   ✓ Texto extraído: 1,245 caracteres
   ✓ Tablas encontradas: 2
   ✓ Imágenes encontradas: 1

2. Procesando con Document Intelligence...
   ✓ Éxito - Tiempo: 1.87s
   ✓ Texto extraído: 1,198 caracteres
   ✓ Tablas encontradas: 2
   ✓ Pares clave-valor: 15

3. Comparando resultados...

📊 RESUMEN DE COMPARACIÓN:
   Ganador: DOCUMENT_INTELLIGENCE
   Similitud de texto: 87%
   Diferencia en tablas: 0
   Recomendación: Document Intelligence mostró mejor rendimiento general
```

## Troubleshooting

### Error: "AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT no está configurado"
- Verifica que el archivo `.env` existe y contiene las credenciales correctas
- Asegúrate de que las variables de entorno estén configuradas

### Error: "No se encontraron documentos para procesar"
- Coloca documentos de prueba en la carpeta `test_documents/`
- Verifica que los archivos tengan extensiones soportadas

### Error de conexión con Azure
- Verifica que el endpoint y la clave API sean correctos
- Confirma que el recurso de Azure esté activo
- Revisa la conectividad a internet

## Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.