# 导入 socket，用于 TCP 服务端监听与收发
import socket
# 导入 threading，基类继承 Thread，每个通道独立线程运行
import threading
# 从 abc 导入抽象基类与 abstractmethod，子类必须实现报文识别与应答构造
from abc import ABC, abstractmethod
# 导入 datetime，用于日志时间戳
from datetime import datetime
# 导入 Optional，表示 build_response 可能不返回数据
from typing import Optional

# 导入监听地址与是否打印十六进制日志的配置
from SCSimulation.config import HOST, LOG_HEX
# 导入定长帧大小与十六进制格式化函数
from SCSimulation.protocol.frame import FRAME_SIZE, format_hex
# 导入共享的堆垛机状态对象
from SCSimulation.simulator.crane_state import CraneState



# 单通道 TCP 服务端抽象基类：绑定一个端口，循环 accept 连接并处理定长帧
class BaseChannelServer(ABC, threading.Thread):

    # name：线程名（如 command/report/alarm）；port：监听端口；state：共享状态
    def __init__(self, name: str, port: int, state: CraneState):
        # 设为守护线程，主进程退出时自动结束
        super().__init__(daemon=True, name=name)
        self.port = port
        self.state = state
        # 停止事件，stop() 时置位，run 循环据此退出
        self._stop_event = threading.Event()
        # 服务端监听套接字，stop 时关闭以打断 accept
        self._server_socket: Optional[socket.socket] = None



    # 请求停止服务：置停止标志并关闭监听套接字
    def stop(self) -> None:
        self._stop_event.set()

        if self._server_socket:
            try:
                self._server_socket.close()
            except OSError:
                # 套接字已关闭时忽略错误
                pass

    # 线程入口：创建监听套接字、bind、accept 循环、处理客户端
    def run(self) -> None:
        # 创建 IPv4 TCP 套接字
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 允许地址重用，重启模拟器时可立即重新绑定同一端口
        self._server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            # 绑定到配置的主机地址与本通道端口
            self._server_socket.bind((HOST, self.port))

        except OSError as exc:
            # 端口被占用时打印提示并结束本线程
            self._log(f"绑定端口失败: {exc}（请关闭占用 {self.port} 的 Socket 工具或其他程序）")
            return

        # 开始监听， backlog 为 1 即可（通常仅 WCS 一个客户端）
        self._server_socket.listen(1)
        # 设置 accept 超时，便于周期性检查 _stop_event
        self._server_socket.settimeout(1.0)
        self._log(f"监听 {HOST}:{self.port}")

        # 主循环：未收到停止信号则持续等待 WCS 连接
        while not self._stop_event.is_set():
            try:
                # 接受新连接，返回客户端套接字与对端地址
                conn, addr = self._server_socket.accept()

            except (TimeoutError, socket.timeout):
                # 超时无连接，继续循环以便检查停止标志
                continue

            except OSError:
                # 监听套接字被关闭（如 stop），退出循环
                break

            self._log(f"WCS 已连接 {addr}")
            # 在当前连接上收发报文直至断开或停止
            self._handle_client(conn, addr)

    # 处理单个 WCS 客户端连接：接收字节流、按 FRAME_SIZE 切帧、回调 _on_frame
    def _handle_client(self, conn: socket.socket, addr) -> None:
        # 单次 recv 超时 1 秒，避免阻塞导致无法响应 stop
        conn.settimeout(1.0)
        # 接收缓冲区，可能累积不足一帧或多帧数据
        buffer = bytearray()

        try:
            while not self._stop_event.is_set():
                try:
                    # 每次最多读取 1024 字节
                    chunk = conn.recv(1024)

                except (TimeoutError, socket.timeout):
                    # 读超时则继续循环
                    continue

                if not chunk:
                    # 对端关闭连接
                    self._log(f"WCS 断开 {addr}")
                    break

                # 将新数据追加到缓冲区
                buffer.extend(chunk)
                # 缓冲区中每凑满一帧就处理一帧
                while len(buffer) >= FRAME_SIZE:
                    # 取出前 FRAME_SIZE 字节作为一帧
                    frame_data = bytes(buffer[:FRAME_SIZE])
                    # 从缓冲区移除已处理的数据
                    del buffer[:FRAME_SIZE]
                    self._on_frame(conn, frame_data)
        finally:
            # 无论正常结束还是异常，关闭客户端连接
            conn.close()



    # 收到完整一帧后的统一处理：日志、过滤、构造应答并发送

    def _on_frame(self, conn: socket.socket, raw: bytes) -> None:
        if LOG_HEX:
            self._log(f"收到数据：{format_hex(raw)}")

        # 子类通过 should_handle 判断是否为本通道关心的报文
        if not self.should_handle(raw):
            self._log("未识别的报文，已忽略（可在 protocol/messages.py 扩展）")
            return

        # 子类构造应答字节
        response = self.build_response(raw)
        if response:
            # 一次性发送完整应答
            conn.sendall(response)
            if LOG_HEX:
                self._log(f"发送数据：{format_hex(response)}")



    # 抽象方法：子类判断该通道是否应处理此报文
    @abstractmethod
    def should_handle(self, raw: bytes) -> bool:
        raise NotImplementedError



    # 抽象方法：子类根据报文与 state 构造应答字节，无应答可返回 None
    @abstractmethod
    def build_response(self, raw: bytes) -> Optional[bytes]:
        raise NotImplementedError



    # 带时间戳与线程名的控制台日志
    def _log(self, message: str) -> None:

        now = datetime.now().strftime("%H:%M:%S")
        print(f"[{now}] [{self.name}] {message}")


