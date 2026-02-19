"""
Configuration management for QuSecVerify framework.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class Config:
    """Configuration manager for QuSecVerify."""
    
    DEFAULT_CONFIG = {
        'log_level': 'INFO',
        'output_dir': 'results',
        'log_dir': 'logs',
        'temp_dir': 'temp',
        
        # SMT Verification settings
        'smt': {
            'solver': 'z3',  # z3 or cvc5
            'timeout': 300,  # seconds
            'max_qubits': 30,
            'enable_optimizations': True,
        },
        
        # Mutation Testing settings
        'mutation': {
            'operators': [
                'gate_substitution',
                'gate_deletion',
                'gate_insertion',
                'qubit_swap',
                'parameter_perturbation',
                'basis_change',
                'measurement_timing',
                'initialization_fault',
                'entanglement_break',
                'phase_flip',
                'amplitude_damping',
                'rotation_error',
                'control_qubit_swap',
                'topology_change',
                'gate_reorder'
            ],
            'max_mutants_per_operator': 10,
            'filter_equivalent': True,
            'parallel_execution': True,
        },
        
        # Statistical Testing settings
        'statistical': {
            'shots': 10000,
            'significance_level': 0.05,
            'confidence_level': 0.99,
            'backend': 'aer_simulator',
            'enable_ancilla_assertions': True,
        },
        
        # QRAM Translation settings
        'qram': {
            'optimize': True,
            'preserve_comments': False,
        },
        
        # Reporting settings
        'report': {
            'format': 'html',  # html, json, pdf
            'include_graphs': True,
            'verbose': True,
        }
    }
    
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """Initialize configuration."""
        self.config = self.DEFAULT_CONFIG.copy()
        if config_dict:
            self._merge_config(config_dict)
        
        # Set from environment variables
        self._load_from_env()
        
    def _merge_config(self, custom_config: Dict[str, Any]):
        """Recursively merge custom config with defaults."""
        def merge_dict(base, update):
            for key, value in update.items():
                if isinstance(value, dict) and key in base:
                    merge_dict(base[key], value)
                else:
                    base[key] = value
        merge_dict(self.config, custom_config)
    
    def _load_from_env(self):
        """Load configuration from environment variables."""
        if 'QUSECVERIFY_OUTPUT_DIR' in os.environ:
            self.config['output_dir'] = os.environ['QUSECVERIFY_OUTPUT_DIR']
        if 'QUSECVERIFY_LOG_LEVEL' in os.environ:
            self.config['log_level'] = os.environ['QUSECVERIFY_LOG_LEVEL']
        if 'QUANTUM_BACKEND' in os.environ:
            self.config['statistical']['backend'] = os.environ['QUANTUM_BACKEND']
    
    @classmethod
    def from_file(cls, config_path: str) -> 'Config':
        """Load configuration from YAML file."""
        with open(config_path, 'r') as f:
            config_dict = yaml.safe_load(f)
        return cls(config_dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Export configuration as dictionary."""
        return self.config.copy()
    
    def save(self, path: str):
        """Save configuration to YAML file."""
        with open(path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False)
    
    def __getattr__(self, name):
        """Allow attribute-style access to config values."""
        if name in self.config:
            return self.config[name]
        raise AttributeError(f"Config has no attribute '{name}'")
    
    def get(self, key: str, default=None):
        """Get configuration value."""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
