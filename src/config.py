"""MC-Template 的默认输入和输出路径。"""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JAR = PROJECT_ROOT / "assets" / "minecraft.jar"
DEFAULT_CUSTOM_STRUCTURES = PROJECT_ROOT / "assets" / "custom_structures"
DEFAULT_OUTPUT = PROJECT_ROOT / "output"
DEFAULT_MAPS_OUTPUT = DEFAULT_OUTPUT / "maps"
