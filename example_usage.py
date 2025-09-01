#!/usr/bin/env python3
"""
Ejemplo de uso del sistema de comparación Docling vs Document Intelligence

Este script muestra cómo usar los procesadores de forma programática
sin usar el script principal main.py
"""

import os
import sys
from pathlib import Path

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.config import Config
from processors.docling_processor import DoclingProcessor
from processors.document_intelligence_processor import DocumentIntelligenceProcessor
from processors.result_comparator import ResultComparator

def ejemplo_procesamiento_individual():
    """
    Ejemplo: Procesar un documento individual con ambos procesadores
    """
    print("=== EJEMPLO: Procesamiento Individual ===")
    
    # Configurar procesadores
    try:
        Config.validate_config()
        
        docling_processor = DoclingProcessor(
            output_dir=os.path.join(Config.RESULTS_DIR, 'docling')
        )
        
        di_processor = DocumentIntelligenceProcessor(
            endpoint=Config.AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT,
            api_key=Config.AZURE_DOCUMENT_INTELLIGENCE_KEY,
            output_dir=os.path.join(Config.RESULTS_DIR, 'document_intelligence')
        )
        
        comparator = ResultComparator(
            output_dir=os.path.join(Config.RESULTS_DIR, 'comparisons')
        )
        
    except Exception as e:
        print(f"Error en configuración: {e}")
        return
    
    # Archivo de ejemplo (reemplaza con tu archivo)
    archivo_ejemplo = "test_documents/mi_documento.pdf"
    
    if not os.path.exists(archivo_ejemplo):
        print(f"Archivo no encontrado: {archivo_ejemplo}")
        print("Coloca un documento de prueba en la carpeta test_documents/")
        return
    
    print(f"Procesando: {archivo_ejemplo}")
    
    # Procesar con Docling
    print("\n1. Procesando con Docling...")
    resultado_docling = docling_processor.process_document(archivo_ejemplo)
    
    # Procesar con Document Intelligence
    print("\n2. Procesando con Document Intelligence...")
    resultado_di = di_processor.process_document(archivo_ejemplo)
    
    # Comparar resultados
    print("\n3. Comparando resultados...")
    comparacion = comparator.compare_results(resultado_docling, resultado_di)
    
    # Mostrar resultados
    print(f"\n📊 Resultados:")
    print(f"   Ganador: {comparacion['overall_assessment']['winner']}")
    print(f"   Similitud de texto: {comparacion['text_comparison']['similarity_score']:.2%}")
    print(f"   Tiempo Docling: {resultado_docling['processing_time']:.2f}s")
    print(f"   Tiempo Document Intelligence: {resultado_di['processing_time']:.2f}s")

def ejemplo_procesamiento_lote():
    """
    Ejemplo: Procesar múltiples documentos en lote
    """
    print("\n=== EJEMPLO: Procesamiento en Lote ===")
    
    # Obtener todos los archivos del directorio de prueba
    archivos = []
    test_dir = Path(Config.TEST_DOCUMENTS_DIR)
    
    for ext in Config.SUPPORTED_FORMATS:
        archivos.extend(test_dir.glob(f"*{ext}"))
    
    archivos = [str(archivo) for archivo in archivos if archivo.name != 'README.md']
    
    if not archivos:
        print("No se encontraron archivos de prueba")
        return
    
    print(f"Archivos encontrados: {len(archivos)}")
    for archivo in archivos:
        print(f"  - {Path(archivo).name}")
    
    # Configurar procesadores
    try:
        docling_processor = DoclingProcessor(
            output_dir=os.path.join(Config.RESULTS_DIR, 'docling')
        )
        
        di_processor = DocumentIntelligenceProcessor(
            endpoint=Config.AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT,
            api_key=Config.AZURE_DOCUMENT_INTELLIGENCE_KEY,
            output_dir=os.path.join(Config.RESULTS_DIR, 'document_intelligence')
        )
        
        comparator = ResultComparator(
            output_dir=os.path.join(Config.RESULTS_DIR, 'comparisons')
        )
        
    except Exception as e:
        print(f"Error en configuración: {e}")
        return
    
    # Procesar archivos
    comparaciones = []
    
    for archivo in archivos:
        print(f"\nProcesando: {Path(archivo).name}")
        
        try:
            # Procesar con ambos
            resultado_docling = docling_processor.process_document(archivo)
            resultado_di = di_processor.process_document(archivo)
            
            # Comparar
            comparacion = comparator.compare_results(resultado_docling, resultado_di)
            comparaciones.append(comparacion)
            
            print(f"  ✓ Completado - Ganador: {comparacion['overall_assessment']['winner']}")
            
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # Generar reporte resumen
    if comparaciones:
        print("\n📈 Generando reporte resumen...")
        resumen = comparator.generate_summary_report(comparaciones)
        
        print(f"\n📋 Resumen Final:")
        print(f"   Documentos procesados: {resumen['total_documents_processed']}")
        print(f"   Ganadores:")
        for procesador, cantidad in resumen['overall_winner_count'].items():
            print(f"     - {procesador}: {cantidad}")
        print(f"   Similitud promedio: {resumen['average_text_similarity']:.1%}")

def ejemplo_configuracion_personalizada():
    """
    Ejemplo: Usar configuraciones personalizadas
    """
    print("\n=== EJEMPLO: Configuración Personalizada ===")
    
    # Usar un modelo específico de Document Intelligence
    modelo_personalizado = "prebuilt-invoice"  # Para facturas
    
    try:
        di_processor = DocumentIntelligenceProcessor(
            endpoint=Config.AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT,
            api_key=Config.AZURE_DOCUMENT_INTELLIGENCE_KEY,
            output_dir=os.path.join(Config.RESULTS_DIR, 'document_intelligence')
        )
        
        # Procesar con modelo específico
        archivo_factura = "test_documents/factura_ejemplo.pdf"
        
        if os.path.exists(archivo_factura):
            print(f"Procesando factura con modelo {modelo_personalizado}...")
            resultado = di_processor.process_document(archivo_factura, modelo_personalizado)
            
            if resultado['success']:
                print(f"✓ Éxito - Pares clave-valor encontrados: {len(resultado['content']['key_value_pairs'])}")
                
                # Mostrar algunos pares clave-valor
                for pair in resultado['content']['key_value_pairs'][:5]:
                    print(f"  {pair['key']}: {pair['value']}")
            else:
                print(f"✗ Error: {resultado['error']}")
        else:
            print(f"Archivo de ejemplo no encontrado: {archivo_factura}")
            
    except Exception as e:
        print(f"Error: {e}")

def main():
    """
    Ejecutar todos los ejemplos
    """
    print("🚀 EJEMPLOS DE USO - Docling vs Document Intelligence")
    print("=" * 60)
    
    try:
        # Validar configuración
        Config.validate_config()
        print("✅ Configuración válida")
        
        # Ejecutar ejemplos
        ejemplo_procesamiento_individual()
        ejemplo_procesamiento_lote()
        ejemplo_configuracion_personalizada()
        
        print("\n🎉 Ejemplos completados")
        print(f"📁 Revisa los resultados en: {Config.RESULTS_DIR}")
        
    except Exception as e:
        print(f"❌ Error de configuración: {e}")
        print("\n💡 Asegúrate de:")
        print("   1. Configurar las variables de entorno en .env")
        print("   2. Tener documentos de prueba en test_documents/")
        print("   3. Instalar todas las dependencias")

if __name__ == '__main__':
    main()