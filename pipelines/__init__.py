"""
Simulated Pipelines — Init
Contains discovery logic to automatically detect and load pipelines.
"""

import os
import pkgutil
import importlib
from auto_ops.utils import setup_logger

logger = setup_logger("auto_ops.discovery")

def discover_pipelines():
    """
    Dynamically discover all pipelines in this directory.
    Each file should expose:
    - PIPELINE_NAME (str)
    - FAILURE_MODES (dict)
    - run_pipeline (function)
    
    Returns:
        dict: {module_name: {name, failure_modes, run_func}}
    """
    pipelines = {}
    
    # Get the directory of the pipelines package
    pkg_dir = os.path.dirname(__file__)
    
    for _, module_name, is_pkg in pkgutil.iter_modules([pkg_dir]):
        if is_pkg:
            continue
            
        # Import the module
        try:
            full_module_name = f"pipelines.{module_name}"
            module = importlib.import_module(full_module_name)
            
            # Check for required attributes
            name = getattr(module, "PIPELINE_NAME", module_name)
            modes = getattr(module, "FAILURE_MODES", {})
            run_func = getattr(module, "run_pipeline", None)
            
            if run_func:
                pipelines[module_name] = {
                    "name": name,
                    "failure_modes": modes,
                    "run_func": run_func
                }
                logger.info(f"Discovered pipeline: {module_name} ({name})")
                
        except Exception as e:
            logger.error(f"Failed to load pipeline {module_name}: {e}")
            
    return pipelines
