"""
Data preprocessing utilities for security vulnerability detection
"""
import re
import numpy as np
from typing import List, Dict, Tuple
import pandas as pd


class CodePreprocessor:
    """Preprocess code for vulnerability detection"""
    
    def __init__(self, max_length: int = 512):
        self.max_length = max_length
        
    def clean_code(self, code: str) -> str:
        """
        Clean and normalize code text
        
        Args:
            code: Raw code string
            
        Returns:
            Cleaned code string
        """
        # Remove excessive whitespace
        code = re.sub(r'\s+', ' ', code)
        
        # Remove comments (basic)
        code = re.sub(r'//.*?$', '', code, flags=re.MULTILINE)
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        code = re.sub(r'#.*?$', '', code, flags=re.MULTILINE)
        
        # Normalize string literals
        code = re.sub(r'"[^"]*"', '"STRING"', code)
        code = re.sub(r"'[^']*'", "'STRING'", code)
        
        return code.strip()
    
    def extract_features(self, code: str) -> Dict[str, any]:
        """
        Extract features from code
        
        Args:
            code: Code string
            
        Returns:
            Dictionary of extracted features
        """
        features = {
            "length": len(code),
            "num_lines": code.count('\n') + 1,
            "num_functions": len(re.findall(r'\b(function|def|void|public|private)\b', code, re.IGNORECASE)),
            "num_strings": len(re.findall(r'["\']', code)),
            "num_numbers": len(re.findall(r'\b\d+\b', code)),
            "has_sql": bool(re.search(r'\b(SELECT|INSERT|UPDATE|DELETE|FROM|WHERE)\b', code, re.IGNORECASE)),
            "has_eval": bool(re.search(r'\beval\s*\(', code, re.IGNORECASE)),
            "has_exec": bool(re.search(r'\bexec\s*\(', code, re.IGNORECASE)),
            "has_shell": bool(re.search(r'\b(system|shell_exec|passthru)\s*\(', code, re.IGNORECASE)),
            "has_file_ops": bool(re.search(r'\b(file_get_contents|fopen|readfile|include|require)\s*\(', code, re.IGNORECASE)),
        }
        return features
    
    def tokenize(self, code: str) -> List[str]:
        """
        Tokenize code into tokens
        
        Args:
            code: Code string
            
        Returns:
            List of tokens
        """
        # Simple tokenization - can be enhanced with proper lexers
        tokens = re.findall(r'\b\w+\b|[^\w\s]', code)
        return tokens[:self.max_length]


class VulnerabilityDataset:
    """Handle vulnerability dataset operations"""
    
    def __init__(self, data_path: str = None):
        self.data_path = data_path
        self.preprocessor = CodePreprocessor()
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """
        Load dataset from file
        
        Args:
            file_path: Path to dataset file
            
        Returns:
            DataFrame with code and labels
        """
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith('.json'):
            df = pd.read_json(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
        
        return df
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare features and labels for training
        
        Args:
            df: DataFrame with 'code' and 'label' columns
            
        Returns:
            Tuple of (features, labels)
        """
        features = []
        labels = []
        
        for _, row in df.iterrows():
            code = row.get('code', '')
            cleaned_code = self.preprocessor.clean_code(code)
            code_features = self.preprocessor.extract_features(cleaned_code)
            features.append(list(code_features.values()))
            labels.append(row.get('label', 0))
        
        return np.array(features), np.array(labels)

