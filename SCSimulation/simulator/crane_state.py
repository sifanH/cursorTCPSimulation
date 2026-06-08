# 导入 threading，用于线程锁与后台任务线程
import threading
# 导入 time，用于模拟任务执行耗时
import time
# 从 dataclasses 导入 dataclass 与 field，定义状态数据类及默认值工厂
from dataclasses import dataclass, field
# 导入默认设备块与任务模拟耗时配置
from SCSimulation.config import DEFAULT_DEVICE_BLOCK, TASK_SIMULATE_SECONDS
# 导入设备状态枚举
from SCSimulation.protocol.constants import DeviceStatus

# 堆垛机模拟器内存状态：多线程共享，读写需加锁

@dataclass
class CraneState:
    # 6 字节设备地址块，默认从配置读取，可被 WCS 指令更新
    device_block: bytes = field(default_factory=lambda: bytes(DEFAULT_DEVICE_BLOCK))
    # 当前设备运行状态（空闲/运行/完成/故障）
    status: DeviceStatus = DeviceStatus.IDLE
    # 报警码，0 表示无报警，非 0 表示存在报警
    alarm_code: int = 0
    # 当前正在执行的任务 ID，无任务时为 0
    current_task_id: int = 0
    # 内部任务序号计数器，每收到新指令自增，用于生成 task_id
    _task_seq: int = 0
    # 保护上述可变字段的互斥锁，repr=False 避免打印时暴露锁对象
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)
    # 线程安全地读取当前设备状态，供 report 应答使用
    def report_status(self) -> DeviceStatus:

        with self._lock:
            return self.status

    # 线程安全地判断是否存在报警，供 alarm 应答使用
    def has_alarm(self) -> bool:
        with self._lock:
            return self.alarm_code != 0

    # 线程安全地生成并返回下一个任务 ID（单调递增）
    def next_task_id(self) -> int:
        with self._lock:
            self._task_seq += 1
            return self._task_seq

    # WCS 下发指令时调用：记录任务 ID、置为运行中，并启动后台模拟线程
    def on_command_received(self, task_id: int) -> None:
        with self._lock:
            self.current_task_id = task_id
            self.status = DeviceStatus.RUNNING
        # 在独立守护线程中模拟任务执行，不阻塞 TCP 应答
        threading.Thread(
            target=self._simulate_task,
            args=(task_id,),
            daemon=True,
            name=f"task-{task_id}",
        ).start()

    # 后台线程：睡眠模拟作业时间，再将状态从 RUNNING 变为 TASK_DONE 最后回到 IDLE
    def _simulate_task(self, task_id: int) -> None:
        # 模拟堆垛机执行任务的耗时
        time.sleep(TASK_SIMULATE_SECONDS)
        with self._lock:
            # 仅当仍是同一任务时才更新，避免旧任务线程覆盖新任务状态
            if self.current_task_id == task_id:
                self.status = DeviceStatus.TASK_DONE

        # 短暂保持“任务完成”状态，便于 WCS 轮询到 TASK_DONE
        time.sleep(1)
        with self._lock:
            # 确认仍是该任务且仍处于完成态后，复位为空闲
            if self.current_task_id == task_id and self.status == DeviceStatus.TASK_DONE:
                self.status = DeviceStatus.IDLE
                self.current_task_id = 0

    # 设置报警码（测试或扩展 API 时可调用）
    def set_alarm(self, code: int) -> None:
        with self._lock:
            self.alarm_code = code

    # 清除报警，将报警码置 0
    def clear_alarm(self) -> None:
        with self._lock:
            self.alarm_code = 0
