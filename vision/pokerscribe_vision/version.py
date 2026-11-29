"""Versions of the package and of its output format.

The package version follows semantic versioning: a minor release may add element types, fields
or backends; only a major release removes or renames them. SCHEMA_VERSION names the JSON shape
of a FrameResult (schemas/frame.schema.json) and changes only when that shape breaks.
"""

__version__ = "0.1.0"
SCHEMA_VERSION = "pokerscribe.vision.frame/1"
