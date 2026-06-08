"""

简易占位协议（16 字节定长帧）



布局（索引从 0 起）：

  [0:2]   帧头 'S5'

  [2]     帧长 0x10

  [3:9]   设备地址块（6 字节，通常与 WCS 查询一致）

  [9]     通道/消息子类型

  [10:13] 数据区（占位，暂填 0）

  [13]    状态/数值字节

  [14:16] 帧尾 0xFF 0x02



真实协议文档到位后，只需修改本模块的解析与组帧逻辑。

"""



# 从 dataclasses 导入 dataclass，用于定义帧数据结构

from dataclasses import dataclass

# 从 typing 导入 Optional，表示可能为 None 的返回值

from typing import Optional



# 从配置模块导入默认设备地址块，组帧时若地址不足 6 字节则使用此默认值

from SCSimulation.config import DEFAULT_DEVICE_BLOCK



# 帧头固定为 ASCII 字符 'S5'，占 2 字节，用于识别本协议报文

FRAME_HEADER = b"S5"

# 帧长字段固定为 0x10（十进制 16），与 FRAME_SIZE 一致

FRAME_LENGTH = 0x10

# 整帧固定 16 字节，收发时按此长度切分

FRAME_SIZE = 16

# 帧尾固定为 0xFF 0x02，占 2 字节，用于校验帧边界

FRAME_TRAILER = bytes([0xFF, 0x02])





# 使用 dataclass 自动生成 __init__ 等，表示一帧解析后的业务字段

@dataclass

class Frame:

    # 设备地址块，6 字节，与 WCS 查询报文中的地址一致

    device_block: bytes

    # 通道/消息子类型，对应帧第 9 字节（如 report、alarm、command）

    channel_code: int

    # 状态或数值字节，对应帧第 13 字节（如设备状态、报警状态）

    status_byte: int



    # 将当前 Frame 对象序列化为 16 字节二进制报文

    def to_bytes(self) -> bytes:

        # 调用 build_frame，传入本帧的三个字段组帧

        return build_frame(self.device_block, self.channel_code, self.status_byte)





# 从原始字节流中解析一帧，格式不合法时返回 None

def parse_frame(data: bytes) -> Optional[Frame]:

    # 数据长度不足 16 字节则无法构成完整帧

    if len(data) < FRAME_SIZE:

        return None

    # 校验帧头、帧长、帧尾是否与本协议约定一致

    if data[0:2] != FRAME_HEADER or data[2] != FRAME_LENGTH or data[14:16] != FRAME_TRAILER:

        return None

    # 校验通过，按字节偏移提取各字段并构造 Frame 对象

    return Frame(

        device_block=bytes(data[3:9]),   # 索引 3~8 为设备地址块

        channel_code=data[9],            # 索引 9 为通道码

        status_byte=data[13],            # 索引 13 为状态字节

    )





# 根据设备块、通道码、状态字节组装 16 字节定长帧

def build_frame(device_block: bytes, channel_code: int, status_byte: int = 0) -> bytes:

    # 若传入地址块不是 6 字节，则回退为配置中的默认设备块

    block = device_block if len(device_block) == 6 else DEFAULT_DEVICE_BLOCK

    # 预分配 16 字节可变缓冲区，后续按索引填充

    body = bytearray(FRAME_SIZE)

    body[0:2] = FRAME_HEADER          # 写入帧头 'S5'

    body[2] = FRAME_LENGTH              # 写入帧长 0x10

    body[3:9] = block                   # 写入 6 字节设备地址块

    body[9] = channel_code & 0xFF       # 写入通道码，& 0xFF 保证单字节范围

    body[10:13] = b"\x00\x00\x00"       # 数据区占位，真实协议到位后在此填充

    body[13] = status_byte & 0xFF       # 写入状态字节，& 0xFF 保证单字节范围

    body[14:16] = FRAME_TRAILER         # 写入帧尾 0xFF 0x02

    # 将 bytearray 转为不可变 bytes 返回

    return bytes(body)





# 将字节序列格式化为十六进制字符串，便于日志打印（如 {53 35 10 ...}）

def format_hex(data: bytes) -> str:

    # 每个字节格式化为两位大写十六进制，用空格连接，外层加大括号

    return "{" + " ".join(f"{b:02X}" for b in data) + "}"


