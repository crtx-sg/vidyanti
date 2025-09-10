"""
Configuration loader for Vidyanti Knowledge Base
Handles loading and validation of configuration files
"""

import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path

class ConfigLoader:
    def __init__(self, config_path: Optional[str] = None):
        """Initialize config loader with path to config file"""
        if config_path is None:
            # Default to kb_config.yaml in the same directory
            config_path = Path(__file__).parent / "kb_config.yaml"
        
        self.config_path = Path(config_path)
        self._config = None
        self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            if not self.config_path.exists():
                raise FileNotFoundError(f"Config file not found: {self.config_path}")
            
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
            
            # Validate required sections
            required_sections = ['database', 'chromadb', 'defaults']
            for section in required_sections:
                if section not in self._config:
                    raise ValueError(f"Required section '{section}' missing from config")
            
            return self._config
        
        except Exception as e:
            print(f"Error loading config: {e}")
            # Return minimal default config
            self._config = self._get_minimal_config()
            return self._config
    
    def _get_minimal_config(self) -> Dict[str, Any]:
        """Return minimal default configuration for fallback"""
        return {
            'database': {'name': 'vidyanti.db'},
            'chromadb': {'storage_path': './chroma_db'},
            'defaults': {
                'embedding_model': 'all-MiniLM-L6-v2',
                'search_algorithm': 'similarity',
                'chunk_size': 1000,
                'chunk_overlap': 200,
                'max_results': 5,
                'similarity_threshold': 0.7,
                'max_keywords': 15
            },
            'embedding_models': {
                'all-MiniLM-L6-v2': {
                    'description': 'Fast and efficient (384 dimensions)',
                    'dimensions': 384
                }
            },
            'search_algorithms': {
                'similarity': {
                    'name': 'Cosine Similarity',
                    'description': 'Standard semantic similarity search'
                }
            }
        }
    
    @property
    def config(self) -> Dict[str, Any]:
        """Get the loaded configuration"""
        if self._config is None:
            self.load_config()
        return self._config
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        Example: get('database.name') returns config['database']['name']
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_embedding_models(self) -> Dict[str, Dict[str, Any]]:
        """Get available embedding models"""
        return self.get('embedding_models', {})
    
    def get_search_algorithms(self) -> Dict[str, Dict[str, Any]]:
        """Get available search algorithms"""
        return self.get('search_algorithms', {})
    
    def get_default_config(self) -> Dict[str, Any]:
        """Get default configuration values"""
        return self.get('defaults', {})
    
    def get_default_tags(self) -> list:
        """Get default tags with colors"""
        return self.get('default_tags', [])
    
    def get_stop_words(self, language: str = 'english') -> list:
        """Get stop words for keyword extraction"""
        return self.get(f'keyword_extraction.stop_words.{language}', [])
    
    def get_chunking_config(self) -> Dict[str, Any]:
        """Get chunking configuration"""
        return self.get('chunking', {})
    
    def get_validation_rules(self) -> Dict[str, Any]:
        """Get validation rules"""
        return self.get('validation', {})
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Get UI configuration"""
        return self.get('ui', {})
    
    def get_performance_config(self) -> Dict[str, Any]:
        """Get performance configuration"""
        return self.get('performance', {})
    
    def validate_model_name(self, model_name: str) -> bool:
        """Validate if model name exists in configuration"""
        models = self.get_embedding_models()
        return model_name in models
    
    def validate_search_algorithm(self, algorithm: str) -> bool:
        """Validate if search algorithm exists in configuration"""
        algorithms = self.get_search_algorithms()
        return algorithm in algorithms
    
    def validate_chunk_size(self, chunk_size: int) -> bool:
        """Validate chunk size against configuration limits"""
        chunking_config = self.get_chunking_config()
        min_size = chunking_config.get('min_chunk_size', 100)
        max_size = chunking_config.get('max_chunk_size', 5000)
        return min_size <= chunk_size <= max_size
    
    def validate_overlap(self, overlap: int, chunk_size: int) -> bool:
        """Validate chunk overlap against configuration limits"""
        chunking_config = self.get_chunking_config()
        min_overlap = chunking_config.get('min_overlap', 0)
        max_overlap = chunking_config.get('max_overlap', 500)
        
        # Overlap should also not exceed chunk size
        max_allowed_overlap = min(max_overlap, chunk_size // 2)
        
        return min_overlap <= overlap <= max_allowed_overlap
    
    def reload_config(self) -> bool:
        """Reload configuration from file"""
        try:
            self.load_config()
            return True
        except Exception as e:
            print(f"Failed to reload config: {e}")
            return False

# Global config instance
_config_instance = None

def get_config() -> ConfigLoader:
    """Get global configuration instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
    return _config_instance

def reload_config() -> bool:
    """Reload global configuration"""
    global _config_instance
    if _config_instance is not None:
        return _config_instance.reload_config()
    else:
        _config_instance = ConfigLoader()
        return True

# Convenience functions
def get_database_name() -> str:
    """Get database name from config"""
    return get_config().get('database.name', 'vidyanti.db')

def get_chromadb_path() -> str:
    """Get ChromaDB storage path from config"""
    return get_config().get('chromadb.storage_path', './chroma_db')

def get_default_embedding_model() -> str:
    """Get default embedding model from config"""
    return get_config().get('defaults.embedding_model', 'all-MiniLM-L6-v2')

def get_available_models() -> Dict[str, str]:
    """Get available models as dict of {model_name: description}"""
    models = get_config().get_embedding_models()
    return {name: info.get('description', name) for name, info in models.items()}

def get_available_algorithms() -> Dict[str, str]:
    """Get available search algorithms as dict of {algorithm_name: description}"""
    algorithms = get_config().get_search_algorithms()
    return {name: info.get('description', name) for name, info in algorithms.items()}