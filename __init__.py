"""ComfyUI Mobile Studio — 独立移动控制台、元数据检测、配方桥与 Photoshop 直发工具箱。"""

from . import preview_ps_bridge  # noqa: F401
from . import metadata_inspector  # noqa: F401
from . import recipe_bridge  # noqa: F401
from . import langbai_styles  # noqa: F401
from . import mobile_bridge  # noqa: F401
from . import routes  # noqa: F401

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}
WEB_DIRECTORY = "./web"
__version__ = "1.0.0"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
