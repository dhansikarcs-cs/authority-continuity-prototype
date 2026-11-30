"""AuthorityCheck UI package.

The authorization engine lives in the top-level authoritycheck.py module.
This package only adapts engine observations for presentation.
"""

from . import backend

__all__ = ["backend"]
