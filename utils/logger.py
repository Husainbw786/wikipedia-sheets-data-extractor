"""
Logging configuration for the FIFA World Cup Finals API
"""
import logging
import sys
from typing import Optional
from datetime import datetime


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels"""
    
    # Color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    def format(self, record):
        # Add color to levelname
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.COLORS['RESET']}"
        
        return super().format(record)


def setup_logger(
    name: str = "fifa_api",
    level: str = "INFO",
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Set up a logger with colored output
    
    Args:
        name: Logger name
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_string: Custom format string
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid adding multiple handlers
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, level.upper()))
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    
    # Create formatter
    if not format_string:
        format_string = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    
    formatter = ColoredFormatter(format_string, datefmt="%Y-%m-%d %H:%M:%S")
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    return logger


def log_api_request(logger: logging.Logger, method: str, path: str, status_code: int, duration: float):
    """
    Log API request details
    
    Args:
        logger: Logger instance
        method: HTTP method
        path: Request path
        status_code: Response status code
        duration: Request duration in seconds
    """
    level = logging.INFO
    if status_code >= 400:
        level = logging.ERROR
    elif status_code >= 300:
        level = logging.WARNING
    
    logger.log(
        level,
        f"{method} {path} - {status_code} - {duration:.3f}s"
    )


def log_extraction_stats(logger: logging.Logger, extracted_count: int, limit: int, duration: float):
    """
    Log Wikipedia extraction statistics
    
    Args:
        logger: Logger instance
        extracted_count: Number of records extracted
        limit: Requested limit
        duration: Extraction duration in seconds
    """
    logger.info(
        f"Wikipedia extraction completed: {extracted_count}/{limit} records in {duration:.3f}s"
    )


def log_sheets_operation(logger: logging.Logger, operation: str, spreadsheet_id: str, rows_affected: int):
    """
    Log Google Sheets operation
    
    Args:
        logger: Logger instance
        operation: Operation type (append, create, etc.)
        spreadsheet_id: Spreadsheet ID
        rows_affected: Number of rows affected
    """
    logger.info(
        f"Google Sheets {operation}: {rows_affected} rows affected in spreadsheet {spreadsheet_id[:10]}..."
    )


# Create default logger
default_logger = setup_logger()
