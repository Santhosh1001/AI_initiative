"""
Configuration Loader
Loads and validates configuration from YAML file
"""

import yaml
import os
from pathlib import Path
from typing import Any, Dict


class ConfigLoader:
    """Loads and manages application configuration"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self._validate_config()
        self._create_directories()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing configuration file: {e}")
    
    def _validate_config(self):
        """Validate required configuration sections"""
        required_sections = ['models', 'vector_store', 'ingestion', 'retrieval', 'generation']
        for section in required_sections:
            if section not in self.config:
                raise ValueError(f"Missing required configuration section: {section}")
    
    def _create_directories(self):
        """Create necessary directories if they don't exist"""
        paths = self.config.get('paths', {})
        
        # Create all user data directories
        for path_key, path_value in paths.items():
            Path(path_value).mkdir(parents=True, exist_ok=True)
        
        # Create vector store directory
        vector_store_dir = self.config['vector_store']['persist_directory']
        Path(vector_store_dir).mkdir(parents=True, exist_ok=True)
        
        # Create cache directory if caching is enabled
        if self.config.get('performance', {}).get('cache', {}).get('enabled', False):
            cache_dir = self.config['performance']['cache']['cache_dir']
            Path(cache_dir).mkdir(parents=True, exist_ok=True)
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        Example: config.get('models.llm.model_name')
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_model_config(self) -> Dict[str, Any]:
        """Get model configuration"""
        return self.config.get('models', {})
    
    def get_vector_store_config(self) -> Dict[str, Any]:
        """Get vector store configuration"""
        return self.config.get('vector_store', {})
    
    def get_retrieval_config(self) -> Dict[str, Any]:
        """Get retrieval configuration"""
        return self.config.get('retrieval', {})
    
    def get_generation_config(self) -> Dict[str, Any]:
        """Get generation configuration"""
        return self.config.get('generation', {})
    
    def get_ingestion_config(self) -> Dict[str, Any]:
        """Get ingestion configuration"""
        return self.config.get('ingestion', {})
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Get UI configuration"""
        return self.config.get('ui', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return self.config.get('logging', {})


# Global configuration instance
_config = None


def get_config(config_path: str = "config/config.yaml") -> ConfigLoader:
    """Get global configuration instance"""
    global _config
    if _config is None:
        _config = ConfigLoader(config_path)
    return _config


def reload_config(config_path: str = "config/config.yaml") -> ConfigLoader:
    """Reload configuration"""
    global _config
    _config = ConfigLoader(config_path)
    return _config
