"""
tests/test_scaffold.py
Project scaffold smoke tests.
"""

import ontology_core


def test_package_exports_version() -> None:
    assert isinstance(ontology_core.__version__, str)
    assert ontology_core.__version__
