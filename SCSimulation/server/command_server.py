# 导入 Optional，与基类 build_response 返回类型一致
from typing import Optional
# 导入 command 报文识别与处理函数
from SCSimulation.protocol.messages import handle_command, is_command_frame
# 导入 TCP 服务端抽象基类
from SCSimulation.server.base_server import BaseChannelServer
# 导入共享堆垛机状态
from SCSimulation.simulator.crane_state import CraneState
# command 通道服务端：监听 WCS 下发指令的端口（默认 2000）

class CommandServer(BaseChannelServer):

    # 初始化时指定线程名 command、端口与共享状态
    def __init__(self, port: int, state: CraneState):
        super().__init__(name="command", port=port, state=state)

    # 仅处理被识别为 command 的 S5 帧（非 report/alarm 轮询）
    def should_handle(self, raw: bytes) -> bool:
        return is_command_frame(raw)

    # 调用业务层处理指令：更新状态、启动模拟任务并返回 COMMAND_ACK 应答
    def build_response(self, raw: bytes) -> Optional[bytes]:
        return handle_command(raw, self.state)


