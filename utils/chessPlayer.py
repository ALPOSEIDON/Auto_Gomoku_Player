from .gtp import GTPBoard, color
from .smartphoneOperate import SmartphoneOperate
from .imgLoader import imgLoader, imgSaver
from .chessRecognize import ChessRecognize, img2board
import os, cv2, time
import random, sys

_default_dir = r"doc/img"
_dafault_format = "png"
_phone_dir = "/storage/emulated/0/Programme"
_waitTime = 50
_double_click_distance = 71.7
_random_distance = 18
class ChessPlayer:
    def __init__(self, start_cmd: str | list, adb_path:str, engine_dir: str | None = None, 
                 img_dir:str = _default_dir, board_size:int = 15, cwd_path = os.getcwd()) -> None:
        self._board = GTPBoard(start_cmd, engine_dir, board_size)
        self._phone = SmartphoneOperate(adb_path=adb_path, cwd_path=cwd_path)
        self._saver = imgSaver(img_dir)
        self._loader= imgLoader(img_dir)
        self._img2chess = ChessRecognize()
        self._chess_img = img2board(ngrid=board_size)
        self._img_dir = img_dir
        # 处理当前已经在场的棋子
        whitenew, blacknew = self._refresh_screen()
        if whitenew is not None and blacknew is not None:
            self._start_without_zero(whitenew, blacknew)

        while True:
            self._refresh()

    def _refresh(self, waitTime:float = 1000):
        """
        "param (float) waitTime" 刷新之后等待的时间，单位ms
        """
        whitenew, blacknew = self._refresh_screen()
        if self._img2chess.mycolor == color.black and whitenew is not None:
            self._board.play_move(whitenew[0][0], whitenew[0][1], color=color.white)
        if self._img2chess.mycolor == color.white and blacknew is not None:
            self._board.play_move(blacknew[0][0], blacknew[0][1], color=color.black)

        if self._board.board.current_player == "black" and self._img2chess.mycolor == color.black \
            or self._board.board.current_player == "white" and self._img2chess.mycolor == color.white:

            x, y, status = self._board.get_move()
            # TODO
            self._double_tap_with_random(x, y)
            if status == False:
                self._stop_composition()

        for _ in range(int(waitTime/_waitTime)):
            cv2.waitKey(_waitTime)
        
    def _refresh_screen(self):
        self._phone.adb_screencap(_phone_dir, f"{self._saver.file_counter}."+_dafault_format)
        self._phone.adb_pull(_phone_dir, f"{self._saver.file_counter}."+_dafault_format, self._img_dir)
        img_path = os.path.join(self._img_dir, f"{self._saver.file_counter}."+_dafault_format)
        img = cv2.imread(img_path)
        if img is None:
            raise RuntimeError(f"img {self._saver.file_counter}."+
                               _dafault_format+f" not found in {self._img_dir}")
        return self._img2chess.chess_from_img(img=img)
        # print(whitenew, blacknew)
        # if whitenew is not None and blacknew is not None:
        #     self._refresh_board(whitenew, blacknew)

    def _start_without_zero(self, whitenew:list[tuple[int,int]], blacknew:list[tuple[int,int]]):
        currentPlayer = self._board.board.current_player
        if currentPlayer == "black":
            if len(blacknew) > 0:
                self._board.play_move(blacknew[0][0], blacknew[0][1], color=color.black)
                blacknew.remove(blacknew[0])
                self._start_without_zero(whitenew, blacknew)
        else:   # currentPlayer == "white"
            if len(whitenew) > 0:
                self._board.play_move(whitenew[0][0], whitenew[0][1], color=color.white)
                whitenew.remove(whitenew[0])
                self._start_without_zero(whitenew, blacknew)

    def _double_tap_with_random(self, x:int, y:int):
        x_pos, y_pos = self._chess_img.coordinate_to_picture(x, y)
        shift_x = random.uniform(-_random_distance, _random_distance)
        shift_y = random.uniform(-_random_distance, _random_distance)
        self._phone.adb_tap(x_pos+shift_x, y_pos+shift_y)
        time_sleep = random.uniform(0.2, 0.5)
        time.sleep(time_sleep)
        shift_x = random.uniform(-_random_distance, _random_distance)
        shift_y = random.uniform(-_random_distance, _random_distance)
        self._phone.adb_tap(x_pos+shift_x, y_pos+shift_y-_double_click_distance)

    def _stop_composition(self):
        self._board.quit()
        sys.exit(0)


if __name__ == "__main__":
    engine_dir = r"D:\Programme\python\ScreenPlayers\backgammon\KataGomo20250206\engine"
    engine_path = os.path.join(engine_dir, "gom15x_trt.exe")

    katagomo_cmd = [
        engine_path, 
        "gtp", 
        "-config", os.path.join(engine_dir, r"..\engine.cfg"), 
        "-model", os.path.join(engine_dir, r"..\weights\zhizi_renju28b_s1600.bin.gz"),
        "-override-config", "basicRule=FREESTYLE"
    ]
    chess = ChessPlayer(start_cmd=katagomo_cmd,
                        adb_path=r"C:\tools\scrcpy-win64-v4.1",
                        engine_dir=engine_dir,
                        img_dir=_default_dir,
                        board_size=15)