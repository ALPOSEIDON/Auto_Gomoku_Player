from sys import exception
from typing import Tuple

import renju
import subprocess
from enum import Enum

# config
# ./engine/gom15x_trt.exe gtp -config ./engine.cfg -model ./weights/zhizi_renju28b_s1600.bin.gz 
#       -override-config basicRule=FREESTYLE        无禁手
# ./engine/gom15x_trt.exe gtp -config ./engine.cfg -model ./weights/zhizi_renju28b_s1600.bin.gz 
#       -override-config basicRule=RENJU            有禁手



Coordinate = Tuple[int, int]
StrCoordinate = Tuple[str, str]
_board_index_ = "ABCDEFGHJKLMNOPQRSTYVWYZ"
def strxy_to_coordinate(pos_x: str, pos_y: str) -> Coordinate:
    """
    Convert string coordinates (e.g. 'h', '8') to 0-based integer coordinates (x, y).
    Supports Excel-style multi-character column names (e.g. 'a'->1, 'z'->23).
    """
    x = _board_index_.index(pos_x) + 1
    y = int(pos_y)
    return (x, y)

def coordinate_to_strxy(x: int, y: int) -> StrCoordinate:
    """
    Convert 0-based integer coordinates (x, y) to string coordinate tuple (pos_x, pos_y).
    Example: (8, 7) -> ('h', '7')
    """
    pos_x = _board_index_[x-1]
    pos_y = str(y)
    return (pos_x, pos_y)

# print(strxy_to_coordinate("H", "7"))
# print(coordinate_to_strxy(8,7))


class GTPOperate:
    def __init__(self, start_cmd:str|list, engine_dir:str | None = None) -> None:
        """
        :param (str|list) start_cmd: 进程引擎启动所需要的命令行字符串或者列表
        :param (str|None) engine_dir: 启动之后dll等固件需要指定的目录
        """
        self.proc = subprocess.Popen(
        start_cmd,
        cwd=engine_dir, # 设置工作目录，确保引擎能找到同级目录下的 DLL
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, # 捕获 stderr，如果编译出错可以看日志
        text=True
        )
        self._check_process()
        print("engine start...")
        self.stdin = self.proc.stdin
        self.stdout = self.proc.stdout

    def _check_process(self) -> None:
        if self.proc == None:
            raise RuntimeError("process is closed unexpectedly, please check reason.")
        

    def send(self, cmd:str):
        if self.stdin != None:
            self.stdin.write(cmd + "\n")
            self.stdin.flush()
        else:
            raise RuntimeError("stdin is closed unexpectedly, please check reason.")
        
        if self.stdout != None:
            lines = []
            while True:
                line = self.stdout.readline()
                if not line: # 防止进程死掉导致死循环
                    break
                if line.strip() == "" and lines: # 读到了最后的空行结束符
                    break
                lines.append(line.strip())
            full_text:str = "".join(lines).strip()

            if full_text.startswith("?"):
                # 调用该方法时可以写一个检查函数应对这种情况，防止模型崩溃
                raise ValueError(f"model outputs unexpectedly: {full_text}")
            elif full_text.startswith("="):
                full_text = full_text.replace("=", "").strip()
                return full_text
            else:
                print("model outputs unexpected symbols: ", end="")
                return full_text
        else:
            raise RuntimeError("stdout is closed unexpectedly, please check reason.")


    def quit(self) -> None:
        if self.stdin != None:
            try:
                self.send("quit")
            except exception as e:
                print(f"send function encounters an error: {e}")
            finally:
                self.proc.terminate()

class color(Enum):
    black = 1
    white = -1

class GTPBoard(GTPOperate):
    """
    这是一个调用模型进行管理与下棋的类。注意黑色先手，然后轮流下棋。棋盘的索引从1开始
    """
    _RULE = renju.Rule.STANDARD
    def __init__(self, start_cmd: str | list, engine_dir: str | None = None, 
                 board_size:int = 15) -> None:
        super().__init__(start_cmd, engine_dir)
        self.board_size = board_size
        self.board = renju.RenjuBoard(board_size=board_size, rule=self._RULE)

    def play_move(self, x:int, y:int, color:color) -> bool:
        """
        棋盘索引从 1 开始，输入的棋盘数据要从 一 开始计数
        """
        current:str = self.board.current_player
        x_str, y_str = coordinate_to_strxy(x, y)

        if color == color.black and current == "black":
            status, reason = self.board.play_move(x-1, y-1)  # 由于renju的索引从0开始，做一下转化
            self.send("play black " + x_str + y_str)
        elif color == color.white and current == "white":
            status, reason = self.board.play_move(x-1, y-1)
            self.send("play white " + x_str + y_str)
        else:
            print("下棋颜色错误")
            raise RuntimeError("the color is not suitable.")
        
        if status != renju.BoardStatus.ONGOING:
            print("game  over.")
            return False
        return True

    def get_move(self) ->Tuple[int, int, bool]:
        """
        棋盘索引从1开始
        """
        current:str = self.board.current_player
        print("thinking "+current+"...")
        txt:str = self.send("genmove " + current)
        print("thinking result: "+txt)
        x_pos:str = txt[0]
        y_pos:str = txt[1:]
        x, y = strxy_to_coordinate(x_pos, y_pos)
        status, reason = self.board.play_move(x-1, y-1)
        print(self.board)
        if status != renju.BoardStatus.ONGOING:
            print("game  over.")
            return x, y, False
        return x, y, True
    
    def clear(self):
        print("clearing board...")
        txt1 = self.send("clear_board")
        txt2 = self.send("clear_cache")
        self.board = renju.RenjuBoard(board_size=self.board_size, rule=self._RULE)
        if len(txt1) + len(txt2) == 0:
            print("cache cleared, next competition can be started then.")
        else:
            print("model encounters unexpected output: ", txt1, txt2, ", restart to clear board...")
            self.clear()


if __name__ == "__main__":
    # test1
    # import os
    # engine_dir = r"D:\Programme\python\ScreenPlayers\backgammon\KataGomo20250206\engine"
    # engine_path = os.path.join(engine_dir, "caro20x_trt.exe")

    # katagomo_cmd = [
    #     engine_path, 
    #     "gtp", 
    #     "-config", os.path.join(engine_dir, r"..\engine.cfg"), 
    #     "-model", os.path.join(engine_dir, r"..\weights\tworule_20x_b18.bin.gz")
    # ]

    # print("正在后台拉起 KataGomo TensorRT 引擎...")
    # print("提示：如果是第一次运行 TensorRT 引擎，它可能需要 1-3 分钟来为你的 RTX 5060 编译优化模型，请耐心等待。")
    # gtp = GTPOperate(katagomo_cmd, engine_dir)
    
    # while True:
    #     print("可以输入命令开始执行")
    #     string:str = input()
    #     print(gtp.send(string))


    # test2
    import os
    engine_dir = r"D:\Programme\python\ScreenPlayers\backgammon\KataGomo20250206\engine"
    engine_path = os.path.join(engine_dir, "gom15x_trt.exe")

    katagomo_cmd = [
        engine_path, 
        "gtp", 
        "-config", os.path.join(engine_dir, r"..\engine.cfg"), 
        "-model", os.path.join(engine_dir, r"..\weights\zhizi_renju28b_s1600.bin.gz"),
        "-override-config", "basicRule=FREESTYLE"
    ]

    print("正在后台拉起 KataGomo TensorRT 引擎...请耐心等待。")
    board = GTPBoard(katagomo_cmd, engine_dir)
    while True:
        x, y , status= board.get_move()
        if status == False:
            board.clear()
            while True:
                x, y , status= board.get_move()
                if status == False:
                    board.clear()
                    break
                pass
            break
        pass




# # 实例化一个 15x15 的标准五子棋/连珠棋盘
# # 它本身就是对局管理器！
# board = renju.RenjuBoard(rule=renju.Rule.STANDARD)

# status, reason = board.play_move(7, 7)

# print(status)

# print(board)
# print(board.current_player)