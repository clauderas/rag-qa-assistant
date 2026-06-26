"""
Processeur de texte pour l'extraction et le nettoyage du contenu des documents.
Supporte PDF, DOCX et TXT avec normalisation du texte.
"""
import re
from typing import List
from pathlib import Path
import PyPDF2
import docx
from app.core.logging_config import app_logger


class TextProcessor:
    """Processeur de texte pour différents formats de documents"""
    
    @staticmethod
    def extract_text(file_path: Path, file_type: str) -> str:
        """
        Extrait le texte d'un document selon son type.
        
        Args:
            file_path: Chemin du fichier
            file_type: Type de document (pdf, docx, txt)
            
        Returns:
            Texte extrait
            
        Raises:
            ValueError: Si le type de fichier n'est pas supporté
        """
        extractors = {
            "pdf": TextProcessor._extract_from_pdf,
            "docx": TextProcessor._extract_from_docx,
            "txt": TextProcessor._extract_from_txt
        }
        
        extractor = extractors.get(file_type)
        if not extractor:
            raise ValueError(f"Type de fichier non supporté : {file_type}")
        
        app_logger.info(f"Extraction du texte du fichier : {file_path}")
        raw_text = extractor(file_path)
        
        # Nettoyage et normalisation
        clean_text = TextProcessor.clean_text(raw_text)
        
        app_logger.info(f"Texte extrait : {len(clean_text)} caractères")
        return clean_text
    
    @staticmethod
    def _extract_from_pdf(file_path: Path) -> str:
        """Extrait le texte d'un fichier PDF"""
        text = []
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
                    app_logger.debug(f"Page {page_num} extraite")
        except Exception as e:
            app_logger.error(f"Erreur extraction PDF : {str(e)}")
            raise
        
        return "\n\n".join(text)
    
    @staticmethod
    def _extract_from_docx(file_path: Path) -> str:
        """Extrait le texte d'un fichier DOCX"""
        try:
            doc = docx.Document(file_path)
            text = []
            for para_num, paragraph in enumerate(doc.paragraphs, 1):
                if paragraph.text.strip():
                    text.append(paragraph.text)
            app_logger.debug(f"DOCX : {len(text)} paragraphes extraits")
            return "\n".join(text)
        except Exception as e:
            app_logger.error(f"Erreur extraction DOCX : {str(e)}")
            raise
    
    @staticmethod
    def _extract_from_txt(file_path: Path) -> str:
        """Extrait le texte d'un fichier TXT avec détection d'encodage"""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    text = file.read()
                app_logger.debug(f"Fichier TXT lu avec l'encodage : {encoding}")
                return text
            except UnicodeDecodeError:
                continue
        
        app_logger.warning(f"Impossible de lire avec les encodages standards, utilisation de latin-1")
        with open(file_path, 'r', encoding='latin-1', errors='ignore') as file:
            return file.read()
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Nettoie et normalise le texte extrait.
        
        Opérations :
        - Suppression des caractères de contrôle
        - Normalisation des espaces
        - Suppression des lignes vides multiples
        - Normalisation des retours à la ligne
        """
        # Suppression des caractères de contrôle (sauf sauts de ligne)
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Normalisation des espaces
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Normalisation des sauts de ligne
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Suppression des espaces en début/fin de lignes
        lines = [line.strip() for line in text.splitlines()]
        text = '\n'.join(line for line in lines if line)
        
        # Normalisation des espaces multiples
        text = re.sub(r' {2,}', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def split_into_sentences(text: str) -> List[str]:
        """Divise le texte en phrases (utilitaire)"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
