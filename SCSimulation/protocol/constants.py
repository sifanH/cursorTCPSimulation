# 从 enum 导入 IntEnum，使枚举成员同时可作为整数使用（如写入帧字节）

from enum import IntEnum





# 通道子类型常量类：对应帧第 9 字节的业务含义（占位协议，可按真实文档替换）

class ChannelCode:

    """通道子类型（帧第 9 字节，占位协议，可按真实文档替换）"""



    # '=' (0x3D)：WCS 向堆垛机发起 report 状态轮询

    REPORT_QUERY = 0x3D

    # '=' (0x3D)：堆垛机向 WCS 回复 report 状态（简易协议与查询同码）

    REPORT_REPLY = 0x3D



    # 'F' (0x46)：WCS 向堆垛机发起 alarm 报警轮询

    ALARM_QUERY = 0x46

    # 'F' (0x46)：堆垛机向 WCS 回复 alarm 状态

    ALARM_REPLY = 0x46



    # 'C' (0x43)：WCS 向堆垛机下发指令（占位，真实协议可扩展字段）

    COMMAND = 0x43

    # 'A' (0x41)：堆垛机向 WCS 回复指令应答（占位）

    COMMAND_ACK = 0x41





# 设备运行状态枚举，值写入应答帧第 13 字节 status_byte

class DeviceStatus(IntEnum):

    # 空闲，无任务执行

    IDLE = 0x00

    # 运行中，正在执行任务

    RUNNING = 0x01

    # 任务已完成

    TASK_DONE = 0x02

    # 故障

    FAULT = 0x03





# 报警状态枚举，值写入 alarm 应答帧第 13 字节

class AlarmStatus(IntEnum):

    # 无报警

    NONE = 0x00

    # 存在活跃报警

    ACTIVE = 0x01


