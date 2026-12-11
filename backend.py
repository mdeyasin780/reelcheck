from pathlib import Path

WHEEL = """Wheel-Version: 1.0\nGenerator: reelcheck\nRoot-Is-Purelib: true\nTag: py3-none-any\n"""

def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    raise RuntimeError("Use reelcheck.py directly; this project intentionally has no build dependency.")

def build_editable(wheel_directory, config_settings=None, metadata_directory=None):
    return build_wheel(wheel_directory, config_settings, metadata_directory)
