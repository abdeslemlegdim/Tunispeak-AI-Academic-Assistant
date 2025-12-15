"""
Language detection and normalization for French, Arabic, and Tunisian Darija.
"""
from typing import Dict, Optional
from langdetect import detect, DetectorFactory
from loguru import logger
import re

# Set seed for consistent results
DetectorFactory.seed = 0


class LanguageDetector:
    """
    Detects and normalizes language for FR/AR/Darija support.
    """
    
    # Darija-specific patterns and keywords
    DARIJA_PATTERNS = [
        # Common Darija words (Latin script) - including numbers with Arabic numerals
        r'\b(chkoun|kifech|kifash|wech|wesh|chwiya|chway|barcha|yezzi|fama|maaneha|chouf|ahla|chneya|chnahwa)\b',
        r'\b(naamel|najmou|na7bou|nrodlou|nkhales|n7adher|nodhkhou|nest3mlou)\b',
        r'\b(ghyeba|maktba|ma7loula|mawjouda|khsart|nji|wa9tech|chhal|thaman)\b',
        r'\b(3andi|andi|mte3i|mte3ek|ya3mlou|yhabthou|ken|fel|bech|alih)\b',
        # Question words with numbers
        r'\b(9adeh|9addech|kadeh|kaddech|9bal|gbal|wala|walla)\b',
        # Verbs with numbers and elimination
        r'\b(n[0-9]|y[0-9]|t[0-9]|[0-9]amel|[0-9]adher|nti3|nti7|eliminer|eliminé|ta3teel)\b',
        # Common Darija words (Arabic script with Tunisian specifics)
        r'(شكون|كيفاش|كيفش|واش|وش|شوية|برشا|يزي|فما|معناها|شوف|أهلا|قداش|قبل)',
        r'(نعمل|نجمو|نحب|نرد|نخلص|نحضر|ندخل|نستعمل)',
        # Mixed script indicators
        r'[a-zA-Z]{2,}.*[\u0600-\u06FF]+|[\u0600-\u06FF]+.*[a-zA-Z]{2,}',
        # Numbers written with Arabic numerals in context
        r'\b(wa7ed|thnin|tletha|arb3a|khamsa|setta|seb3a|thmenya|tes9a|3achra)\b',
    ]
    
    FRENCH_CONFIDENCE_THRESHOLD = 0.8
    ARABIC_CONFIDENCE_THRESHOLD = 0.8
    
    def __init__(self):
        """Initialize language detector."""
        logger.info("Initialized LanguageDetector for FR/AR/Darija")
        self.darija_regex = re.compile('|'.join(self.DARIJA_PATTERNS), re.IGNORECASE)
    
    def detect_language(self, text: str) -> Dict[str, any]:
        """
        Detect language of input text.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with language code and confidence
        """
        if not text or len(text.strip()) < 3:
            return {"language": "unknown", "confidence": 0.0, "is_darija": False}
        
        # Check for Darija patterns first
        is_darija = self._is_darija(text)
        
        try:
            # Detect base language
            detected_lang = detect(text)
            confidence = 0.9  # langdetect doesn't provide confidence directly
            
            # Map language codes
            lang_map = {
                "fr": "fr",
                "ar": "ar",
                "en": "fr",  # Default to French for English (might be transliterated Darija)
            }
            
            base_lang = lang_map.get(detected_lang, "fr")
            
            # Override with Darija if patterns detected
            if is_darija:
                language = "tn"
                confidence = 0.95
            else:
                language = base_lang
            
            result = {
                "language": language,
                "confidence": confidence,
                "is_darija": is_darija,
                "detected_base": detected_lang
            }
            
            logger.debug(f"Detected language: {language} (confidence: {confidence})")
            return result
            
        except Exception as e:
            logger.warning(f"Language detection failed: {e}. Defaulting to French.")
            return {"language": "fr", "confidence": 0.5, "is_darija": False}
    
    def _is_darija(self, text: str) -> bool:
        """
        Check if text contains Darija-specific patterns.
        
        Args:
            text: Input text
            
        Returns:
            True if Darija patterns detected
        """
        # Check for Darija patterns
        if self.darija_regex.search(text):
            return True
        
        # Check for mixed script (Latin + Arabic)
        has_latin = bool(re.search(r'[a-zA-Z]', text))
        has_arabic = bool(re.search(r'[\u0600-\u06FF]', text))
        
        if has_latin and has_arabic:
            return True
        
        return False
    
    def normalize_darija(self, text: str) -> str:
        """
        Normalize Darija text and translate to French keywords for better search.
        
        Args:
            text: Darija text
            
        Returns:
            Normalized text with French equivalents
        """
        # Normalize and add French translations for key words
        normalized = text
        
        # Darija -> French mapping for better search
        darija_to_french = {
            # Question words
            "chkoun": "qui",
            "kifech": "comment",
            "kifash": "comment",
            "wech": "quoi",
            "wesh": "est-ce que",
            "chhal": "combien",
            "9adeh": "combien",
            "9addech": "combien",
            "kadeh": "combien",
            "kaddech": "combien",
            "wa9tech": "quand",
            "wين": "où",
            "aji": "où",
            "wala": "ou",
            "walla": "ou",
            "chneya": "quoi",
            "chnahwa": "quoi",
            "9bal": "avant",
            "gbal": "avant",
            
            # Common verbs
            "naamel": "faire",
            "najmou": "pouvoir",
            "na7bou": "vouloir",
            "nrodlou": "créer compte",
            "nkhales": "payer",
            "n7adher": "préparer",
            "nodhkhou": "entrer",
            "nest3mlou": "utiliser",
            "nti3": "éviter éliminer",
            "nti7": "éviter éliminer absence",
            "nti7ou": "éviter éliminer absence",
            "yhabbtou": "éliminer",
            "eliminer": "éliminer absence",
            "eliminé": "éliminé absence",
            
            # Nouns
            "ghyeba": "absence",
            "ghyebet": "absences",
            "absence": "absence",
            "absences": "absences",
            "absent": "absent",
            "maktba": "bibliothèque",
            "ma7loula": "ouvert",
            "mawjouda": "disponible",
            "carte": "carte",
            "thaman": "prix",
            "examenat": "examens",
            "min": "de",
            "ta3teel": "élimination",
            "éliminé": "éliminé",
            
            # Adjectives/Adverbs
            "khsart": "perdu",
            "barcha": "beaucoup",
            "chwiya": "peu",
            "yezzi": "suffit",
            "fama": "il y a",
            
            # Prepositions
            "fel": "dans",
            "bech": "pour",
            "3andi": "j'ai",
            "mte3i": "mon",
            "mte3ek": "ton",
            "w": "et",
        }
        
        # Add French translations alongside Darija
        words = normalized.split()
        expanded_words = []
        
        for word in words:
            word_lower = word.lower().strip('?!.,')
            expanded_words.append(word)
            
            # Add French equivalent if found
            if word_lower in darija_to_french:
                french_equiv = darija_to_french[word_lower]
                if french_equiv not in normalized.lower():
                    expanded_words.append(french_equiv)
        
        normalized = ' '.join(expanded_words)
        
        # Arabic script normalization
        arabic_replacements = {
            'أ': 'ا',
            'إ': 'ا',
            'آ': 'ا',
            'ة': 'ه',
        }
        
        for old, new in arabic_replacements.items():
            normalized = normalized.replace(old, new)
        
        return normalized
    
    def transliterate_if_needed(self, text: str, target_script: str = "latin") -> str:
        """
        Transliterate text if needed.
        
        Args:
            text: Input text
            target_script: Target script (latin or arabic)
            
        Returns:
            Transliterated text (placeholder for now)
        """
        # This would require a proper transliteration library
        # For now, return original text
        logger.debug(f"Transliteration requested but not implemented yet")
        return text
    
    def get_supported_languages(self) -> list:
        """
        Get list of supported languages.
        
        Returns:
            List of language codes
        """
        return ["fr", "ar", "tn"]


class LanguageNormalizer:
    """
    Normalizes queries for better retrieval across languages.
    """
    
    def __init__(self, detector: Optional[LanguageDetector] = None):
        """
        Initialize normalizer.
        
        Args:
            detector: Language detector instance
        """
        self.detector = detector or LanguageDetector()
    
    def normalize_query(self, query: str) -> Dict[str, any]:
        """
        Normalize query for retrieval.
        
        Args:
            query: User query
            
        Returns:
            Dictionary with normalized query and metadata
        """
        # Detect language
        lang_info = self.detector.detect_language(query)
        
        # Normalize based on language
        normalized = query.strip()
        
        if lang_info["is_darija"]:
            normalized = self.detector.normalize_darija(normalized)
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return {
            "original": query,
            "normalized": normalized,
            "language": lang_info["language"],
            "confidence": lang_info["confidence"],
            "is_darija": lang_info.get("is_darija", False)
        }
