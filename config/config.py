import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Azure Document Intelligence
    AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT = os.getenv('AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT')
    AZURE_DOCUMENT_INTELLIGENCE_KEY = os.getenv('AZURE_DOCUMENT_INTELLIGENCE_KEY')
    
    # Directorios del proyecto
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    TEST_DOCUMENTS_DIR = os.path.join(BASE_DIR, 'test_documents')
    RESULTS_DIR = os.path.join(BASE_DIR, 'results')
    
    # Configuraciones de procesamiento
    SUPPORTED_FORMATS = ['.pdf', '.docx', '.xlsx', '.png', '.jpg', '.jpeg', '.tiff']
    
    # Configuraciones de salida
    OUTPUT_FORMAT = 'json'
    INCLUDE_CONFIDENCE_SCORES = True
    EXTRACT_TABLES = True
    EXTRACT_IMAGES = True
    
    @classmethod
    def validate_config(cls):
        if not cls.AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT no está configurado")
        if not cls.AZURE_DOCUMENT_INTELLIGENCE_KEY:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_KEY no está configurado")
        
        # Crear directorios si no existen
        os.makedirs(cls.TEST_DOCUMENTS_DIR, exist_ok=True)
        os.makedirs(cls.RESULTS_DIR, exist_ok=True)
        os.makedirs(os.path.join(cls.RESULTS_DIR, 'docling'), exist_ok=True)
        os.makedirs(os.path.join(cls.RESULTS_DIR, 'document_intelligence'), exist_ok=True)
        os.makedirs(os.path.join(cls.RESULTS_DIR, 'comparisons'), exist_ok=True)