# 导入 Optional，与基类 build_response 返回类型一致
from typing import Optional
# 导入 report 轮询识别与应答构造函数
from SCSimulation.protocol.messages import handle_report_poll, is_report_query
# 导入 TCP 服务端抽象基类
from SCSimulation.server.base_server import BaseChannelServer
# 导入共享堆垛机状态
from SCSimulation.simulator.crane_state import CraneState

# report 通道服务端：监听 WCS 轮询设备状态的端口（默认 4000）

class ReportServer(BaseChannelServer):
    # 初始化时指定线程名 report、端口与共享状态
    def __init__(self, port: int, state: CraneState):
        super().__init__(name="report", port=port, state=state)

    # 仅处理通道码为 REPORT_QUERY 的轮询帧
    def should_handle(self, raw: bytes) -> bool:
        return is_report_query(raw)

    # 根据 state 当前设备状态构造 REPORT_REPLY 应答帧
    def build_response(self, raw: bytes) -> Optional[bytes]:
        return handle_report_poll(raw, self.state)

