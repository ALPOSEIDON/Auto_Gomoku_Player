import subprocess
import os
from multiprocessing.pool import ThreadPool
import time, queue
from queue import Queue
import threading

# C:\tools\scrcpy-win64-v4.1>adb shell screencap -p /storage/emulated/0/Programme/screenshot.png

# C:\tools\scrcpy-win64-v4.1>adb pull /storage/emulated/0/Programme/screenshot.png
# /storage/emulated/0/Programme/screenshot.png: 1 file pulled, 0 skipped. 20.6 MB/s (200996 bytes in 0.009s)

# C:\tools\scrcpy-win64-v4.1>adb pull /storage/emulated/0/Programme/screenshot.png C:/tools
# /storage/emulated/0/Programme/screenshot.png: 1 file pulled, 0 skipped. 23.2 MB/s (200996 bytes in 0.008s)

class SmartphoneOperate:
    def __init__(self, adb_path, cwd_path = os.getcwd()) -> None:
        cmd_list = [
            os.path.join(adb_path, "adb.exe"),
            "shell", "-tt"
        ]
        self.proc = subprocess.Popen(
            cmd_list,
            cwd=cwd_path, # 设置工作目录，确保引擎能找到同级目录下的 DLL
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, # 捕获 stderr，如果编译出错可以看日志
            text=True
        )
        self.stdin = self.proc.stdin
        self.stdout = self.proc.stdout
        # 用于读取输出防止阻塞的线程池
        self.pool = ThreadPool(processes=1)
        self._queue = Queue()
        self._readthread = threading.Thread(target=self._read_thread, daemon=True)
        self._readthread.start()

    def read_line_with_timeout(self, timeout=0.02, debug_output:bool = True) -> str | None:
        # 将 readline 任务提交给线程池
        if self.stdout != None:
            async_result = self.pool.apply_async(self.stdout.readline)
            try:
                # 尝试在指定时间内获取结果
                line = async_result.get(timeout=timeout)
                return line
            except Exception: # 2026年 Python 3.11+ 标准，会抛出 TimeoutError
                if debug_output:
                    print(f"经过 {timeout}s 后没有读取到，超时")
                return None
        else:
            raise RuntimeError("stdout is closed unexpectedly, please check reason.")
        
    def read_lines_with_timeout(self, timeout=0.02, debug_output:bool = True) -> str | None:
        # 将 readline 任务提交给线程池
        if self.stdout != None:
            lines:list[str] = []
            while True:
                try:
                    async_result = self.pool.apply_async(self.stdout.readline)
                    # 尝试在指定时间内获取结果
                    line:str = async_result.get(timeout=timeout)
                    lines.append(line)
                except Exception: # 2026年 Python 3.11+ 标准，会抛出 TimeoutError
                    if lines:       # lines 非空，读取到数据
                        print(lines)
                    elif debug_output:
                        print(f"经过 {timeout}s 后没有读取到，超时")
                    return None
        else:
            raise RuntimeError("stdout is closed unexpectedly, please check reason.")
        
    def read_lines(self, timeout=0.02, debug_output:bool = True) -> str | None:
        lines:list[str] = []
        while True:
            try:
                # 尝试在指定时间内获取结果
                line:str = self._queue.get(timeout=timeout)
                lines.append(line)
            except queue.Empty: # 2026年 Python 3.11+ 标准，会抛出 TimeoutError
                if lines:       # lines 非空，读取到数据
                    print(lines)
                elif debug_output:
                    print(f"经过 {timeout}s 后没有读取到，超时")
                return None

    def send_shell(self,  cmd:str, have_return:bool = False, 
                   timeout:float=0.01, debug_output:bool = True):
        if self.stdin != None:
            self.stdin.write(cmd + "\n")
            self.stdin.flush()
        else:
            raise RuntimeError("stdin is closed unexpectedly, please check reason.")
        
        if have_return:
            self.read_lines(timeout=timeout, debug_output=debug_output)

    def adb_tap(self, x:float, y:float) -> None:
        self.send_shell("input tap " + str(x) + ' ' + str(y), have_return=False)

    def adb_swipe(self, x1:float, y1:float, x2:float, y2:float, time:float) -> None:
        """
        :param (float) time: 以 ms 为单位
        """
        self.send_shell("input swipe " + str(x1) + ' ' + str(y1) + ' ' + str(x2)  
                        + ' ' + str(y2)  + ' ' + str(time), have_return=False)
        
    def adb_text(self, txt:str) -> None:
        self.send_shell("input text " + '\"' + txt + '\"', have_return=False)

    def adb_keyevent(self, key:int) -> None:
        self.send_shell("input keyevent " + str(key), have_return=False)

    def adb_screencap(self, save_dir:str, save_name:str) -> None:
        """
        :param (str) save_name: 需要标注保存的图片类型，例如test.png
        """
        self.send_shell("screencap -p " + os.path.join(save_dir, save_name).replace("\\", "/"), 
                        have_return=True, debug_output=True)

    def _read_thread(self):
        while True:
            if self.stdout != None:
                line = self.stdout.readline()
                print(line)
                if line:
                    self._queue.put(line)
            
            else:
                raise RuntimeError("stdout is closed unexpectedly, please check reason.")


if __name__ == "__main__":
    phone = SmartphoneOperate(r"C:\tools\scrcpy-win64-v4.1")
    phone.read_lines()
    phone.adb_text("Hello, World!")
    phone.adb_tap(544, 1839)
    phone.adb_swipe(45, 500, 45, 400, 20)
    phone.adb_screencap("/storage/emulated/0/Progamme", "screenshot1.png")
    # phone.send_shell("logcat", have_return=True)
    # print(phone.stdout)