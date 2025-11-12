"""
Sistema de logging centralizado

Fornece logging estruturado para toda a aplicação com suporte a:
- Console output
- File output
- Diferentes níveis de logging
- Formatação consistente
"""

import logging
import logging.handlers
from pathlib import Path
from config.settings import LOGGING_CONFIG

def setup_logger(name: str) -> logging.Logger:
    """
    Configura um logger com handlers para console e arquivo
    
    Args:
        name: Nome do logger (tipicamente __name__)
    
    Returns:
        logging.Logger: Logger configurado
    """
    logger = logging.getLogger(name)
    
    # Não adicionar handlers se já existem
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, LOGGING_CONFIG["level"]))
    
    # Formatter
    formatter = logging.Formatter(
        fmt=LOGGING_CONFIG["format"],
        datefmt=LOGGING_CONFIG["date_format"]
    )
    
    # Handler para console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOGGING_CONFIG["level"]))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Handler para arquivo
    log_file = Path(LOGGING_CONFIG["file"])
    log_file.parent.mkdir(exist_ok=True)
    
    file_handler = logging.handlers.RotatingFileHandler(
        filename=str(log_file),
        maxBytes=10485760,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(getattr(logging, LOGGING_CONFIG["level"]))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger
