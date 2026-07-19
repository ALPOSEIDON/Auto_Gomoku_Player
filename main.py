import os, argparse, signal, sys
from pydoc import describe
import utils as ut

engine_dir = r"D:\Programme\python\ScreenPlayers\backgammon\KataGomo20250206\engine"
engine_path = os.path.join(engine_dir, "gom15x_trt.exe")
_default_dir = r"doc/img"

# 左上，右上，左下，右下 （坐标） 先纵坐标，再横坐标    人机对局等# 棋盘的网格
# 顺序为： _grid_board_size1, _whole_board_size1, _origin_grid_size1 
chess_args = [
    [[[225,12], [225, 347], [560,12], [560,347]],    # 人机对局等
    [[205, 3], [205, 357], [583, 3], [583,357]],
    [[676,37], [676,1048], [1680,37],[1680,1048]],],

    [[[210,12], [210, 347], [545,12], [545,347]],    # 真人对战
    [[190, 3], [190, 357], [568, 3], [568,357]],
    [[630,37], [630,1048], [1634,37],[1634,1048]],],
]


def exit_handler(fig, frame):
    """
    重构退出信号，防止线程阻塞
    """
    print("\n检测到 Ctrl+C，正在退出程序...")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, exit_handler)     # 注册退出信号
    arg = argparse.ArgumentParser(description="五子棋下棋启动脚本")
    arg.add_argument("-o", "--offensive", action="store_false", help="是否是先手，默认为是的。")
    arg.add_argument("-c", "--change_board", default=0, type=int, help="由于对局不同，棋盘位置有时也需要改变")

    args = arg.parse_args()

    ut.change_board(chess_args[args.change_board][0],
                    chess_args[args.change_board][1],
                    chess_args[args.change_board][2])

    katagomo_cmd = [
        engine_path, 
        "gtp", 
        "-config", os.path.join(engine_dir, r"..\engine.cfg"), 
        "-model", os.path.join(engine_dir, r"..\weights\zhizi_renju28b_s1600.bin.gz"),
        "-override-config", "basicRule=FREESTYLE"   # RENJU  FREESTYLE
    ]
    ut.ChessPlayer(start_cmd=katagomo_cmd,
                adb_path=r"C:\tools\scrcpy-win64-v4.1",
                engine_dir=engine_dir,
                img_dir=_default_dir,
                board_size=15,
                color=ut.color.black if args.offensive else ut.color.white)

if __name__ == "__main__":
    main()
