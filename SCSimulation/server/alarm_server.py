# 导入 Optional，与基类 build_response 返回类型一致
from typing import Optional
# 导入 alarm 轮询识别与应答构造函数
from SCSimulation.protocol.messages import handle_alarm_poll, is_alarm_query
# 导入 TCP 服务端抽象基类
from SCSimulation.server.base_server import BaseChannelServer
# 导入共享堆垛机状态
from SCSimulation.simulator.crane_state import CraneState

# alarm 通道服务端：监听 WCS 轮询报警的端口（默认 6000）
class AlarmServer(BaseChannelServer):

    # 初始化时指定线程名 alarm、端口与共享状态
    def __init__(self, port: int, state: CraneState):
        super().__init__(name="alarm", port=port, state=state)

    # 仅处理通道码为 ALARM_QUERY 的轮询帧
    def should_handle(self, raw: bytes) -> bool:
        return is_alarm_query(raw)

    # 根据 state 中报警码构造 ALARM_REPLY 应答帧
    def build_response(self, raw: bytes) -> Optional[bytes]:
        return handle_alarm_poll(raw, self.state)


