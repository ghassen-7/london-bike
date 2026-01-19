"""Streamlit caching utilities."""

import streamlit as st
from functools import wraps
from typing import Callable, Any


def smart_cache_data(func: Callable) -> Callable:
    """
    Wrapper for st.cache_data with better error handling.
    
    Use for functions returning data (DataFrames, arrays, etc.).
    """
    cached = st.cache_data(func)
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return cached(*args, **kwargs)
        except Exception as e:
            st.warning(f"Cache error in {func.__name__}: {e}")
            return func(*args, **kwargs)
    
    return wrapper


def smart_cache_resource(func: Callable) -> Callable:
    """
    Wrapper for st.cache_resource with better error handling.
    
    Use for functions returning non-serializable objects (models, connections, etc.).
    """
    cached = st.cache_resource(func)
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return cached(*args, **kwargs)
        except Exception as e:
            st.warning(f"Cache error in {func.__name__}: {e}")
            return func(*args, **kwargs)
    
    return wrapper


# Export decorators for easy import
__all__ = ["smart_cache_data", "smart_cache_resource"]
