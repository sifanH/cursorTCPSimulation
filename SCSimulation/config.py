# 堆垛机模拟器全局配置（协议细节就绪后在此调整）



# TCP 监听地址，0.0.0.0 表示本机所有网卡均可连接

HOST = "0.0.0.0"



# WCS 连接堆垛机 command 通道的端口：下发任务/指令

PORT_COMMAND = 2000

# WCS 连接堆垛机 report 通道的端口：轮询设备状态（约每 2 秒）

PORT_REPORT = 4000

# WCS 连接堆垛机 alarm 通道的端口：轮询报警（约每 2~3 秒）

PORT_ALARM = 6000



# 默认设备地址块（帧字节 3~8），与 WCS 轮询报文保持一致；有真实协议后按文档修改

DEFAULT_DEVICE_BLOCK = bytes([0x01, 0x03, 0x05, 0x03, 0x08, 0x01])



# 模拟任务执行耗时（秒）：收到 command 后状态为 RUNNING，经过此时长后变为 TASK_DONE

TASK_SIMULATE_SECONDS = 5



# 是否在控制台打印收发报文的十六进制内容，便于联调

LOG_HEX = True


