"""

堆垛机 TCP 模拟器入口

角色：TCP Server（堆垛机）

端口：

  2000 - command  WCS 下发指令

  4000 - report   WCS 轮询状态（约每 2 秒）

  6000 - alarm    WCS 轮询报警（约每 2~3 秒）

启动：在 SCSimulation 目录下执行  python SCmain.py

"""
# 导入 signal，注册 Ctrl+C 等信号的处理函数
import signal
# 导入 sys，用于收到停止信号后退出进程
import sys


# 从同目录 config 导入三个通道的端口号
from config import PORT_ALARM, PORT_COMMAND, PORT_REPORT
# 从 server 包导入三个通道的 TCP 服务线程类
from server import AlarmServer, CommandServer, ReportServer
# 从 simulator 包导入堆垛机状态，三通道共享同一实例
from simulator import CraneState

# 程序主入口：创建状态、启动三通道服务、等待退出信号

def main() -> None:
    # 创建全局唯一的堆垛机状态对象，command/report/alarm 共用
    state = CraneState()
    # 三个服务端线程，分别绑定 command、report、alarm 端口
    servers = [
        CommandServer(PORT_COMMAND, state),
        ReportServer(PORT_REPORT, state),
        AlarmServer(PORT_ALARM, state),
    ]

    # 依次启动三个守护线程，各自在 run() 中 bind 并 accept

    for server in servers:
        server.start()

    # 控制台提示模拟器已就绪及监听端口

    print("堆垛机模拟器已启动")
    print(f"  command -> 0.0.0.0:{PORT_COMMAND}")
    print(f"  report  -> 0.0.0.0:{PORT_REPORT}")
    print(f"  alarm   -> 0.0.0.0:{PORT_ALARM}")
    print("按 Ctrl+C 停止")

    # 定义信号处理：停止所有服务线程并退出主进程
    def shutdown(*_args):
        print("\n正在停止...")
        for server in servers:
            server.stop()
        sys.exit(0)

    # Unix/Linux 及 Windows 控制台 Ctrl+C
    signal.signal(signal.SIGINT, shutdown)
    # Windows 特有：Ctrl+Break
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, shutdown)

    # 主线程阻塞等待，直至收到信号触发 shutdown；不占用 CPU
    import threading
    threading.Event().wait()

# 仅在被直接执行时调用 main，作为模块导入时不自动启动

if __name__ == "__main__":
    main()


