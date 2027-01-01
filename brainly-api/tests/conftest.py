"""Pytest configuration and fixtures."""

import pytest


def pytest_configure(config: pytest.Config):
    """Register custom markers."""
    config.addinivalue_line("markers", "live: marks tests as live (require real API keys)")
