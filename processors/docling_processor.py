import os
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import PdfFormatOption

class DoclingProcessor:
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Configurar opciones de pipeline para PDF
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = True
        pipeline_options.do_table_structure = True
        pipeline_options.table_structure_options.do_cell_matching = True
        
        # Inicializar el convertidor
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )
    
    def process_document(self, file_path: str) -> Dict[str, Any]:
        start_time = time.time()
        file_path = Path(file_path)
        
        try:
            # Convertir documento
            result = self.converter.convert(file_path)
            
            # Extraer información
            extracted_data = {
                'processor': 'docling',
                'file_name': file_path.name,
                'file_path': str(file_path),
                'processing_time': time.time() - start_time,
                'timestamp': datetime.now().isoformat(),
                'success': True,
                'error': None,
                'content': {
                    'text': result.document.export_to_markdown(),
                    'tables': self._extract_tables(result),
                    'images': self._extract_images(result),
                    'metadata': self._extract_metadata(result)
                },
                'statistics': {
                    'total_pages': len(result.document.pages) if hasattr(result.document, 'pages') else 0,
                    'total_tables': len(self._extract_tables(result)),
                    'total_images': len(self._extract_images(result)),
                    'text_length': len(result.document.export_to_markdown())
                }
            }
            
        except Exception as e:
            extracted_data = {
                'processor': 'docling',
                'file_name': file_path.name,
                'file_path': str(file_path),
                'processing_time': time.time() - start_time,
                'timestamp': datetime.now().isoformat(),
                'success': False,
                'error': str(e),
                'content': None,
                'statistics': None
            }
        
        # Guardar resultado
        self._save_result(extracted_data)
        return extracted_data
    
    def _extract_tables(self, result) -> List[Dict[str, Any]]:
        tables = []
        try:
            for page in result.document.pages:
                for table in page.tables:
                    table_data = {
                        'page_number': page.page_no,
                        'table_id': table.id if hasattr(table, 'id') else len(tables),
                        'rows': table.num_rows if hasattr(table, 'num_rows') else 0,
                        'columns': table.num_cols if hasattr(table, 'num_cols') else 0,
                        'data': table.export_to_dataframe().to_dict('records') if hasattr(table, 'export_to_dataframe') else [],
                        'raw_text': str(table)
                    }
                    tables.append(table_data)
        except Exception as e:
            print(f"Error extrayendo tablas: {e}")
        
        return tables
    
    def _extract_images(self, result) -> List[Dict[str, Any]]:
        images = []
        try:
            for page in result.document.pages:
                for image in page.images:
                    image_data = {
                        'page_number': page.page_no,
                        'image_id': image.id if hasattr(image, 'id') else len(images),
                        'bbox': image.bbox.model_dump() if hasattr(image, 'bbox') else None,
                        'caption': getattr(image, 'caption', ''),
                        'description': str(image)
                    }
                    images.append(image_data)
        except Exception as e:
            print(f"Error extrayendo imágenes: {e}")
        
        return images
    
    def _extract_metadata(self, result) -> Dict[str, Any]:
        metadata = {}
        try:
            if hasattr(result.document, 'meta'):
                metadata = result.document.meta.model_dump() if hasattr(result.document.meta, 'model_dump') else {}
        except Exception as e:
            print(f"Error extrayendo metadata: {e}")
        
        return metadata
    
    def _save_result(self, data: Dict[str, Any]):
        filename = f"docling_{data['file_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Resultado guardado en: {output_path}")
    
    def process_multiple_documents(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        results = []
        for file_path in file_paths:
            print(f"Procesando con Docling: {file_path}")
            result = self.process_document(file_path)
            results.append(result)
        
        return results