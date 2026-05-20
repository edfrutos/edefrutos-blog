"""
Batería de tests funcionales — wrapper deprecado.

Preferir: pytest tests/integration/test_functional.py -v
"""
from __future__ import annotations

import sys
import warnings

import pytest


def main() -> int:
    warnings.warn(
        'test_functional.py está deprecado. Usa: pytest tests/integration/test_functional.py -v',
        DeprecationWarning,
        stacklevel=1,
    )
    print('⚠️  Redirigiendo a pytest (tests/integration/test_functional.py)…\n')
    return pytest.main(['-v', 'tests/integration/test_functional.py'])


if __name__ == '__main__':
    sys.exit(main())
