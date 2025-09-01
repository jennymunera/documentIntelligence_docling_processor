#!/usr/bin/env python3

import os
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Any

# Agregar el directorio actual al path para importar módulos locales
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.config import Config
from processors.docling_processor import DoclingProcessor
from processors.document_intelligence_processor import DocumentIntelligenceProcessor
from processors.result_comparator import ResultComparator

def setup_directories():
    """Crear directorios necesarios si no existen"""
    try:
        Config.validate_config()
        print("Configuración validada correctamente")
    except ValueError as e:
        print(f"Error de configuración: {e}")
        print("Por favor, configura las variables de entorno en un archivo .env")
        return False
    return True

def get_test_documents(test_dir: str) -> List[str]:
    """Obtener lista de documentos de prueba"""
    test_path = Path(test_dir)
    if not test_path.exists():
        print(f"Directorio de documentos de prueba no existe: {test_dir}")
        return []
    
    documents = []
    for ext in Config.SUPPORTED_FORMATS:
        documents.extend(test_path.glob(f"*{ext}"))
    
    return [str(doc) for doc in documents]

def process_single_document(file_path: str, processors: Dict[str, Any], comparator: ResultComparator) -> Dict[str, Any]:
    """Procesar un documento con ambos procesadores y comparar resultados"""
    print(f"\n{'='*60}")
    print(f"Procesando: {Path(file_path).name}")
    print(f"{'='*60}")
    
    # Procesar con Docling
    print("\n1. Procesando con Docling...")
    docling_result = processors['docling'].process_document(file_path)
    
    if docling_result['success']:
        print(f"   ✓ Éxito - Tiempo: {docling_result['processing_time']:.2f}s")
        print(f"   ✓ Texto extraído: {len(docling_result['content']['text'])} caracteres")
        print(f"   ✓ Tablas encontradas: {len(docling_result['content']['tables'])}")
        print(f"   ✓ Imágenes encontradas: {len(docling_result['content']['images'])}")
    else:
        print(f"   ✗ Error: {docling_result['error']}")
    
    # Procesar con Document Intelligence
    print("\n2. Procesando con Document Intelligence...")
    di_result = processors['document_intelligence'].process_document(file_path)
    
    if di_result['success']:
        print(f"   ✓ Éxito - Tiempo: {di_result['processing_time']:.2f}s")
        print(f"   ✓ Texto extraído: {len(di_result['content']['text'])} caracteres")
        print(f"   ✓ Tablas encontradas: {len(di_result['content']['tables'])}")
        print(f"   ✓ Pares clave-valor: {len(di_result['content']['key_value_pairs'])}")
    else:
        print(f"   ✗ Error: {di_result['error']}")
    
    # Comparar resultados
    print("\n3. Comparando resultados...")
    comparison = comparator.compare_results(docling_result, di_result)
    
    # Mostrar resumen de comparación
    print(f"\n📊 RESUMEN DE COMPARACIÓN:")
    print(f"   Ganador: {comparison['overall_assessment']['winner'].upper()}")
    print(f"   Similitud de texto: {comparison['text_comparison']['similarity_score']:.2%}")
    print(f"   Diferencia en tablas: {comparison['table_comparison']['table_count_difference']}")
    print(f"   Recomendación: {comparison['overall_assessment']['recommendation']}")
    
    return comparison

def process_multiple_documents(file_paths: List[str], processors: Dict[str, Any], comparator: ResultComparator) -> List[Dict[str, Any]]:
    """Procesar múltiples documentos"""
    comparisons = []
    
    print(f"\n🚀 INICIANDO PROCESAMIENTO DE {len(file_paths)} DOCUMENTOS")
    print(f"{'='*80}")
    
    for i, file_path in enumerate(file_paths, 1):
        print(f"\n[{i}/{len(file_paths)}] Procesando documento...")
        try:
            comparison = process_single_document(file_path, processors, comparator)
            comparisons.append(comparison)
        except Exception as e:
            print(f"Error procesando {file_path}: {e}")
            continue
    
    return comparisons

def generate_final_report(comparisons: List[Dict[str, Any]], comparator: ResultComparator):
    """Generar reporte final"""
    print(f"\n📈 GENERANDO REPORTE FINAL...")
    print(f"{'='*80}")
    
    summary = comparator.generate_summary_report(comparisons)
    
    print(f"\n📋 REPORTE RESUMEN:")
    print(f"   Documentos procesados: {summary['total_documents_processed']}")
    print(f"   Ganadores por procesador:")
    for processor, count in summary['overall_winner_count'].items():
        print(f"     - {processor}: {count} documentos")
    
    print(f"\n⏱️  TIEMPOS PROMEDIO DE PROCESAMIENTO:")
    print(f"   Docling: {summary['average_processing_times']['docling']:.2f}s")
    print(f"   Document Intelligence: {summary['average_processing_times']['document_intelligence']:.2f}s")
    
    print(f"\n✅ TASAS DE ÉXITO:")
    print(f"   Docling: {summary['success_rates']['docling']:.1%}")
    print(f"   Document Intelligence: {summary['success_rates']['document_intelligence']:.1%}")
    
    print(f"\n📝 SIMILITUD PROMEDIO DE TEXTO: {summary['average_text_similarity']:.1%}")
    
    print(f"\n💡 RECOMENDACIONES:")
    for rec in summary['recommendations']:
        print(f"   • {rec}")
    
    return summary

def main():
    parser = argparse.ArgumentParser(description='Comparar extracción de documentos: Docling vs Document Intelligence')
    parser.add_argument('--file', '-f', type=str, help='Procesar un archivo específico')
    parser.add_argument('--dir', '-d', type=str, help='Procesar todos los archivos en un directorio')
    parser.add_argument('--model', '-m', type=str, default='prebuilt-layout', 
                       help='Modelo de Document Intelligence a usar (default: prebuilt-layout)')
    
    args = parser.parse_args()
    
    # Configurar directorios
    if not setup_directories():
        return 1
    
    # Inicializar procesadores
    print("🔧 Inicializando procesadores...")
    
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
        
        processors = {
            'docling': docling_processor,
            'document_intelligence': di_processor
        }
        
        print("✅ Procesadores inicializados correctamente")
        
    except Exception as e:
        print(f"❌ Error inicializando procesadores: {e}")
        return 1
    
    # Determinar archivos a procesar
    file_paths = []
    
    if args.file:
        if os.path.exists(args.file):
            file_paths = [args.file]
        else:
            print(f"❌ Archivo no encontrado: {args.file}")
            return 1
    elif args.dir:
        file_paths = get_test_documents(args.dir)
    else:
        # Usar directorio de documentos de prueba por defecto
        file_paths = get_test_documents(Config.TEST_DOCUMENTS_DIR)
    
    if not file_paths:
        print("❌ No se encontraron documentos para procesar")
        print(f"   Coloca documentos en: {Config.TEST_DOCUMENTS_DIR}")
        print(f"   Formatos soportados: {', '.join(Config.SUPPORTED_FORMATS)}")
        return 1
    
    print(f"📁 Documentos encontrados: {len(file_paths)}")
    for path in file_paths:
        print(f"   • {Path(path).name}")
    
    # Procesar documentos
    try:
        comparisons = process_multiple_documents(file_paths, processors, comparator)
        
        if comparisons:
            generate_final_report(comparisons, comparator)
            print(f"\n🎉 PROCESAMIENTO COMPLETADO")
            print(f"   Resultados guardados en: {Config.RESULTS_DIR}")
        else:
            print("❌ No se pudieron procesar documentos")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️  Procesamiento interrumpido por el usuario")
        return 1
    except Exception as e:
        print(f"❌ Error durante el procesamiento: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())