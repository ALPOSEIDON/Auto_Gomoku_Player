import subprocess
import os
from multiprocessing.pool import ThreadPool
from queue import Queue
import threading

# C:\tools\scrcpy-win64-v4.1>adb shell screencap -p /storage/emulated/0/Programme/screenshot.png

# C:\tools\scrcpy-win64-v4.1>adb pull /storage/emulated/0/Programme/screenshot.png
# /storage/emulated/0/Programme/screenshot.png: 1 file pulled, 0 skipped. 20.6 MB/s (200996 bytes in 0.009s)

# C:\tools\scrcpy-win64-v4.1>adb pull /storage/emulated/0/Programme/screenshot.png C:/tools
# /storage/emulated/0/Programme/screenshot.png: 1 file pulled, 0 skipped. 23.2 MB/s (200996 bytes in 0.008s)

class SmartphoneOperate:
    def __init__(self, adb_path:str, cwd_path = os.getcwd()) -> None:
        self.adb_path = adb_path
        self.cwd_path = cwd_path
        cmd_list = [
            os.path.join(adb_path, "adb.exe"),
            "shell"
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
        
    def read_lines(self, timeout=0.02):
        lines:list[str] = []
        while True:
            try:
                line:str = self._queue.get()
                if "__CMD_END__" in line:
                    # lines.append(line)
                    return lines
                else:
                    lines.append(line)
            except Exception as e:
                print(f"遇到错误 {e}")

    def send_shell(self,  cmd:str, have_return:bool = False, 
                   timeout:float=0.01, debug_output:bool = True):
        if self.stdin != None:
            self.stdin.write(cmd + "\n")
            self.stdin.write("echo __CMD_END__\n")
            self.stdin.flush()
        else:
            raise RuntimeError("stdin is closed unexpectedly, please check reason.")
        
        if have_return:
            lines = self.read_lines(timeout=timeout)
            if lines:
                print(lines)
            else:
                # print("Process runs successfully, no debug output.")
                pass
        else:
            self.read_lines(timeout=timeout)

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
                if line:
                    self._queue.put(line)
            else:
                raise RuntimeError("stdout is closed unexpectedly, please check reason.")
            
    def adb_pull(self, src_dir:str, src_name:str, dst_dir:str, 
                 timeout:float=2.0, debug_output:bool=True):
        cmd_list = [
            os.path.join(self.adb_path, "adb.exe"),
            "pull",
            os.path.join(src_dir, src_name).replace("\\", "/"), 
            dst_dir
        ]
        self.adb_run_once(cmd_list, timeout=timeout, debug_output=debug_output)
        

    def adb_run_once(self, cmd_list:str|list, cwd:str|None = None, 
                     timeout:float=1.0, debug_output:bool=True) -> str | None:
        try:
            # subprocess.run 是同步阻塞的，它会乖乖等待手机执行完毕
            result = subprocess.run(
                cmd_list,
                cwd=cwd if cwd != None else self.cwd_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,  # 捕获错误，方便调试
                text=True,
                encoding='utf-8',
                errors='ignore',         # 忽略可能存在的诡异控制字符乱码
                timeout=timeout          # 防止手机突然拔掉导致代码无限等
            )
            # 如果执行有报错，打印 stderr，但依然可以返回内容
            if result.returncode != 0 and result.stderr:
                print(f"手机端执行出错 (Code {result.returncode}): {result.stderr.strip()}")
                return result.stderr.strip()
            if debug_output:
                if result.stderr.strip():
                    print(result.stderr.strip())
                if result.stdout.strip():
                    print(result.stdout.strip())
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            print(f"执行命令 '{cmd_list}' 超过了 {timeout}s，已强制终止！")
            return None
        except Exception as e:
            print(f"发生异常: {e}")
            return None


if __name__ == "__main__":
    phone = SmartphoneOperate(r"C:\tools\scrcpy-win64-v4.1")
    phone.adb_text("Hello, World!")
    phone.adb_tap(544, 1839)
    phone.adb_swipe(45, 500, 45, 400, 20)
    phone.adb_screencap("/storage/emulated/0/Progamme", "screenshot1.png")
    phone.send_shell("echo World!", have_return=True)
    phone.adb_pull("/storage/emulated/0/Programme", "screenshot.png" , "C:/tools")
    # phone.send_shell("logcat", have_return=True)
    # print(phone.stdout)