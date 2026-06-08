# 从 frame 子模块导出帧类与解帧、组帧函数，供外部统一引用

from .frame import Frame, parse_frame, build_frame

# 从 constants 子模块导出通道码与状态枚举

from .constants import ChannelCode, DeviceStatus, AlarmStatus



# 定义本包对外公开的符号列表，控制 from SCSimulation.protocol import * 的行为

__all__ = [

    "Frame",

    "parse_frame",

    "build_frame",

    "ChannelCode",

    "DeviceStatus",

    "AlarmStatus",

]


