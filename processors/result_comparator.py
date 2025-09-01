import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Tuple
import difflib
from collections import Counter

class ResultComparator:
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def compare_results(self, docling_result: Dict[str, Any], di_result: Dict[str, Any]) -> Dict[str, Any]:
        comparison = {
            'comparison_timestamp': datetime.now().isoformat(),
            'file_name': docling_result.get('file_name', 'unknown'),
            'processors_compared': ['docling', 'document_intelligence'],
            'processing_times': {
                'docling': docling_result.get('processing_time', 0),
                'document_intelligence': di_result.get('processing_time', 0)
            },
            'success_status': {
                'docling': docling_result.get('success', False),
                'document_intelligence': di_result.get('success', False)
            },
            'text_comparison': self._compare_text_extraction(docling_result, di_result),
            'table_comparison': self._compare_table_extraction(docling_result, di_result),
            'image_comparison': self._compare_image_extraction(docling_result, di_result),
            'statistics_comparison': self._compare_statistics(docling_result, di_result),
            'overall_assessment': {}
        }
        
        # Calcular evaluación general
        comparison['overall_assessment'] = self._calculate_overall_assessment(comparison)
        
        # Guardar comparación
        self._save_comparison(comparison)
        
        return comparison
    
    def _compare_text_extraction(self, docling_result: Dict[str, Any], di_result: Dict[str, Any]) -> Dict[str, Any]:
        docling_text = ""
        di_text = ""
        
        if docling_result.get('success') and docling_result.get('content'):
            docling_text = docling_result['content'].get('text', '')
        
        if di_result.get('success') and di_result.get('content'):
            di_text = di_result['content'].get('text', '')
        
        # Calcular similitud
        similarity = self._calculate_text_similarity(docling_text, di_text)
        
        return {
            'docling_text_length': len(docling_text),
            'document_intelligence_text_length': len(di_text),
            'similarity_score': similarity,
            'length_difference': abs(len(docling_text) - len(di_text)),
            'docling_word_count': len(docling_text.split()) if docling_text else 0,
            'document_intelligence_word_count': len(di_text.split()) if di_text else 0,
            'readability_assessment': {
                'docling': self._assess_text_readability(docling_text),
                'document_intelligence': self._assess_text_readability(di_text)
            }
        }
    
    def _compare_table_extraction(self, docling_result: Dict[str, Any], di_result: Dict[str, Any]) -> Dict[str, Any]:
        docling_tables = []
        di_tables = []
        
        if docling_result.get('success') and docling_result.get('content'):
            docling_tables = docling_result['content'].get('tables', [])
        
        if di_result.get('success') and di_result.get('content'):
            di_tables = di_result['content'].get('tables', [])
        
        return {
            'docling_table_count': len(docling_tables),
            'document_intelligence_table_count': len(di_tables),
            'table_count_difference': abs(len(docling_tables) - len(di_tables)),
            'docling_table_details': self._analyze_tables(docling_tables, 'docling'),
            'document_intelligence_table_details': self._analyze_tables(di_tables, 'document_intelligence'),
            'table_structure_comparison': self._compare_table_structures(docling_tables, di_tables)
        }
    
    def _compare_image_extraction(self, docling_result: Dict[str, Any], di_result: Dict[str, Any]) -> Dict[str, Any]:
        docling_images = []
        di_images = []
        
        if docling_result.get('success') and docling_result.get('content'):
            docling_images = docling_result['content'].get('images', [])
        
        if di_result.get('success') and di_result.get('content'):
            di_images = di_result['content'].get('images', [])
        
        return {
            'docling_image_count': len(docling_images),
            'document_intelligence_image_count': len(di_images),
            'image_count_difference': abs(len(docling_images) - len(di_images)),
            'docling_image_details': self._analyze_images(docling_images),
            'document_intelligence_image_details': self._analyze_images(di_images)
        }
    
    def _compare_statistics(self, docling_result: Dict[str, Any], di_result: Dict[str, Any]) -> Dict[str, Any]:
        docling_stats = docling_result.get('statistics', {})
        di_stats = di_result.get('statistics', {})
        
        return {
            'docling_statistics': docling_stats,
            'document_intelligence_statistics': di_stats,
            'page_count_comparison': {
                'docling': docling_stats.get('total_pages', 0),
                'document_intelligence': di_stats.get('total_pages', 0),
                'match': docling_stats.get('total_pages', 0) == di_stats.get('total_pages', 0)
            }
        }
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        if not text1 and not text2:
            return 1.0
        if not text1 or not text2:
            return 0.0
        
        # Usar SequenceMatcher para calcular similitud
        matcher = difflib.SequenceMatcher(None, text1.lower(), text2.lower())
        return matcher.ratio()
    
    def _assess_text_readability(self, text: str) -> Dict[str, Any]:
        if not text:
            return {'score': 0, 'assessment': 'No text extracted'}
        
        # Métricas básicas de legibilidad
        sentences = text.count('.') + text.count('!') + text.count('?')
        words = len(text.split())
        characters = len(text)
        
        # Detectar texto mal formateado
        special_chars_ratio = sum(1 for c in text if not c.isalnum() and not c.isspace()) / len(text) if text else 0
        
        readability_score = 0
        assessment = []
        
        if words > 0:
            readability_score += 20
            assessment.append("Texto extraído")
        
        if sentences > 0:
            readability_score += 20
            assessment.append("Estructura de oraciones detectada")
        
        if special_chars_ratio < 0.1:
            readability_score += 30
            assessment.append("Bajo nivel de caracteres especiales")
        
        if '\n' in text:
            readability_score += 15
            assessment.append("Estructura de párrafos preservada")
        
        if len(text.split()) / max(sentences, 1) < 50:
            readability_score += 15
            assessment.append("Longitud de oraciones razonable")
        
        return {
            'score': readability_score,
            'assessment': '; '.join(assessment),
            'metrics': {
                'word_count': words,
                'sentence_count': sentences,
                'character_count': characters,
                'special_chars_ratio': special_chars_ratio
            }
        }
    
    def _analyze_tables(self, tables: List[Dict[str, Any]], processor: str) -> Dict[str, Any]:
        if not tables:
            return {'total_cells': 0, 'average_size': 0, 'has_data': False}
        
        total_cells = 0
        total_rows = 0
        total_cols = 0
        
        for table in tables:
            if processor == 'docling':
                total_rows += table.get('rows', 0)
                total_cols += table.get('columns', 0)
                total_cells += table.get('rows', 0) * table.get('columns', 0)
            else:  # document_intelligence
                total_rows += table.get('row_count', 0)
                total_cols += table.get('column_count', 0)
                total_cells += len(table.get('cells', []))
        
        return {
            'total_cells': total_cells,
            'average_rows': total_rows / len(tables) if tables else 0,
            'average_columns': total_cols / len(tables) if tables else 0,
            'has_data': total_cells > 0
        }
    
    def _analyze_images(self, images: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            'total_images': len(images),
            'has_captions': sum(1 for img in images if img.get('caption') or img.get('description')),
            'has_positioning': sum(1 for img in images if img.get('bbox') or img.get('bounding_regions'))
        }
    
    def _compare_table_structures(self, docling_tables: List[Dict], di_tables: List[Dict]) -> Dict[str, Any]:
        return {
            'structure_similarity': 'similar' if len(docling_tables) == len(di_tables) else 'different',
            'docling_has_structured_data': any(table.get('data') for table in docling_tables),
            'di_has_structured_data': any(table.get('cells') for table in di_tables)
        }
    
    def _calculate_overall_assessment(self, comparison: Dict[str, Any]) -> Dict[str, Any]:
        scores = {'docling': 0, 'document_intelligence': 0}
        
        # Evaluar éxito de procesamiento
        if comparison['success_status']['docling']:
            scores['docling'] += 25
        if comparison['success_status']['document_intelligence']:
            scores['document_intelligence'] += 25
        
        # Evaluar calidad de texto
        text_comp = comparison['text_comparison']
        docling_readability = text_comp['readability_assessment']['docling']['score']
        di_readability = text_comp['readability_assessment']['document_intelligence']['score']
        
        scores['docling'] += docling_readability * 0.3
        scores['document_intelligence'] += di_readability * 0.3
        
        # Evaluar extracción de tablas
        table_comp = comparison['table_comparison']
        if table_comp['docling_table_details']['has_data']:
            scores['docling'] += 20
        if table_comp['document_intelligence_table_details']['has_data']:
            scores['document_intelligence'] += 20
        
        # Evaluar extracción de imágenes
        image_comp = comparison['image_comparison']
        if image_comp['docling_image_count'] > 0:
            scores['docling'] += 10
        if image_comp['document_intelligence_image_count'] > 0:
            scores['document_intelligence'] += 10
        
        # Evaluar velocidad (menor tiempo = mejor)
        processing_times = comparison['processing_times']
        if processing_times['docling'] < processing_times['document_intelligence']:
            scores['docling'] += 15
        elif processing_times['document_intelligence'] < processing_times['docling']:
            scores['document_intelligence'] += 15
        
        winner = 'docling' if scores['docling'] > scores['document_intelligence'] else 'document_intelligence'
        if scores['docling'] == scores['document_intelligence']:
            winner = 'tie'
        
        return {
            'scores': scores,
            'winner': winner,
            'score_difference': abs(scores['docling'] - scores['document_intelligence']),
            'recommendation': self._generate_recommendation(comparison, scores)
        }
    
    def _generate_recommendation(self, comparison: Dict[str, Any], scores: Dict[str, float]) -> str:
        recommendations = []
        
        if not comparison['success_status']['docling']:
            recommendations.append("Docling falló en el procesamiento")
        if not comparison['success_status']['document_intelligence']:
            recommendations.append("Document Intelligence falló en el procesamiento")
        
        text_similarity = comparison['text_comparison']['similarity_score']
        if text_similarity < 0.5:
            recommendations.append("Baja similitud en extracción de texto - revisar calidad del documento")
        
        if comparison['table_comparison']['table_count_difference'] > 2:
            recommendations.append("Gran diferencia en detección de tablas")
        
        if not recommendations:
            if scores['docling'] > scores['document_intelligence']:
                recommendations.append("Docling mostró mejor rendimiento general")
            elif scores['document_intelligence'] > scores['docling']:
                recommendations.append("Document Intelligence mostró mejor rendimiento general")
            else:
                recommendations.append("Ambos procesadores mostraron rendimiento similar")
        
        return '; '.join(recommendations)
    
    def _save_comparison(self, comparison: Dict[str, Any]):
        filename = f"comparison_{comparison['file_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(comparison, f, indent=2, ensure_ascii=False)
        
        print(f"Comparación guardada en: {output_path}")
    
    def generate_summary_report(self, comparisons: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not comparisons:
            return {'error': 'No hay comparaciones para generar reporte'}
        
        summary = {
            'report_timestamp': datetime.now().isoformat(),
            'total_documents_processed': len(comparisons),
            'overall_winner_count': Counter([comp['overall_assessment']['winner'] for comp in comparisons]),
            'average_processing_times': {
                'docling': sum(comp['processing_times']['docling'] for comp in comparisons) / len(comparisons),
                'document_intelligence': sum(comp['processing_times']['document_intelligence'] for comp in comparisons) / len(comparisons)
            },
            'success_rates': {
                'docling': sum(1 for comp in comparisons if comp['success_status']['docling']) / len(comparisons),
                'document_intelligence': sum(1 for comp in comparisons if comp['success_status']['document_intelligence']) / len(comparisons)
            },
            'average_text_similarity': sum(comp['text_comparison']['similarity_score'] for comp in comparisons) / len(comparisons),
            'recommendations': self._generate_overall_recommendations(comparisons)
        }
        
        # Guardar reporte resumen
        filename = f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        return summary
    
    def _generate_overall_recommendations(self, comparisons: List[Dict[str, Any]]) -> List[str]:
        recommendations = []
        
        winner_counts = Counter([comp['overall_assessment']['winner'] for comp in comparisons])
        
        if winner_counts['docling'] > winner_counts['document_intelligence']:
            recommendations.append("Docling mostró mejor rendimiento general en la mayoría de documentos")
        elif winner_counts['document_intelligence'] > winner_counts['docling']:
            recommendations.append("Document Intelligence mostró mejor rendimiento general en la mayoría de documentos")
        else:
            recommendations.append("Ambos procesadores mostraron rendimiento equilibrado")
        
        avg_similarity = sum(comp['text_comparison']['similarity_score'] for comp in comparisons) / len(comparisons)
        if avg_similarity < 0.7:
            recommendations.append("Considerar mejorar la calidad de los documentos de entrada")
        
        return recommendations