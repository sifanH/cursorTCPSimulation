"""

报文业务层（占位实现）



收到 WCS 报文后在此构造应答；真实协议字段含义确定后，扩展本文件即可。

"""



# 导入通道码、设备状态、报警状态等协议常量

from SCSimulation.protocol.constants import AlarmStatus, ChannelCode, DeviceStatus

# 导入组帧、解帧工具函数

from SCSimulation.protocol.frame import build_frame, parse_frame

# 导入堆垛机模拟状态对象，应答内容依赖其当前状态

from SCSimulation.simulator.crane_state import CraneState





# 处理 report 端口上的 WCS 轮询，返回堆垛机当前设备状态应答帧

def handle_report_poll(raw: bytes, state: CraneState) -> bytes:

    # 尝试从 WCS 发来的原始字节解析帧结构

    frame = parse_frame(raw)

    # 优先使用请求帧中的设备块，解析失败则用模拟器内存中的设备块

    device_block = frame.device_block if frame else state.device_block

    # 从状态机读取当前设备状态并转为整数，供写入应答帧

    status = int(state.report_status())

    # 组帧：通道码 REPORT_REPLY，状态字节为当前设备状态

    return build_frame(device_block, ChannelCode.REPORT_REPLY, status)





# 处理 alarm 端口上的 WCS 轮询，返回是否有报警的应答帧

def handle_alarm_poll(raw: bytes, state: CraneState) -> bytes:

    # 解析 WCS 轮询报文

    frame = parse_frame(raw)

    # 确定应答中使用的设备地址块

    device_block = frame.device_block if frame else state.device_block

    # 根据模拟器是否存有报警码，选择 ACTIVE 或 NONE 作为状态字节

    status = int(AlarmStatus.ACTIVE) if state.has_alarm() else int(AlarmStatus.NONE)

    # 组帧：通道码 ALARM_REPLY，状态字节为报警状态

    return build_frame(device_block, ChannelCode.ALARM_REPLY, status)





# 处理 command 端口上的 WCS 指令，更新模拟器状态并返回应答帧

def handle_command(raw: bytes, state: CraneState) -> bytes:

    # 解析 WCS 下发的指令帧

    frame = parse_frame(raw)

    # 若解析成功，用请求中的设备块更新模拟器，保持与 WCS 一致

    if frame:

        state.device_block = frame.device_block



    # 占位逻辑：任意合法 command 帧均视为下发新任务，分配任务 ID 并启动模拟执行

    state.on_command_received(task_id=state.next_task_id())

    # 应答帧使用的设备块：来自请求帧或模拟器默认值

    device_block = frame.device_block if frame else state.device_block

    # 组帧：通道码 COMMAND_ACK，状态字节为 RUNNING 表示已接收并开始执行

    return build_frame(device_block, ChannelCode.COMMAND_ACK, int(DeviceStatus.RUNNING))





# 判断原始字节是否为 report 轮询报文（供 ReportServer 过滤）

def is_report_query(raw: bytes) -> bool:

    # 解析帧并检查通道码是否为 REPORT_QUERY

    frame = parse_frame(raw)

    return frame is not None and frame.channel_code == ChannelCode.REPORT_QUERY





# 判断原始字节是否为 alarm 轮询报文（供 AlarmServer 过滤）

def is_alarm_query(raw: bytes) -> bool:

    # 解析帧并检查通道码是否为 ALARM_QUERY

    frame = parse_frame(raw)

    return frame is not None and frame.channel_code == ChannelCode.ALARM_QUERY





# 判断原始字节是否应按 command 处理（供 CommandServer 过滤）

def is_command_frame(raw: bytes) -> bool:

    # 无法解析为合法帧则不是 command

    frame = parse_frame(raw)

    if frame is None:

        return False

    # 占位规则：非 report/alarm 轮询的合法 S5 帧均视为 command

    return frame.channel_code not in (

        ChannelCode.REPORT_QUERY,

        ChannelCode.ALARM_QUERY,

    )


