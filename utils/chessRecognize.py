from turtle import shape

import cv2, os, numpy as np
from .gtp import color
from .coordinate import strxy_to_coordinate, coordinate_to_strxy

RecTangles = list[tuple[float,float,float,float]]   # x, y, w, h

# 左上，右上，左下，右下 （坐标） 先纵坐标，再横坐标
_grid_board_size:list  = [[225,12], [225, 347], [560,12], [560,347]]    # 棋盘的网格
_whole_board_size:list = [[205, 3], [205, 357], [583, 3], [583,357]]
_origin_grid_size:list =  [[676,37], [676,1048], [1680,37],[1680,1048]]

def change_board(ls1:list, ls2:list, ls3:list):
    global _grid_board_size, _whole_board_size, _origin_grid_size
    assert len(ls1) == 4 and len(ls1[0]) ==2 , "ls1's length isn't suitable"
    assert len(ls2) == 4 and len(ls2[0]) ==2 , "ls2's length isn't suitable"
    assert len(ls3) == 4 and len(ls3[0]) ==2 , "ls3's length isn't suitable"
    _grid_board_size  = ls1
    _whole_board_size = ls2
    _origin_grid_size = ls3

def getContours(imgOrigin:cv2.typing.MatLike, img:cv2.typing.MatLike, 
                color:color, color_range:list) -> tuple[cv2.typing.MatLike, RecTangles]:
    imgOrigin = imgOrigin.copy()
    if color == color.black:
        img = cv2.bitwise_not(img)
    contours,hierarchy = cv2.findContours(img,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    tangles = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        # print(area)
        if area>100:
            cv2.drawContours(imgOrigin, [cnt], -1, (255, 0, 0), 3)
            peri = cv2.arcLength(cnt,True)
            # print(peri)
            approx = cv2.approxPolyDP(cnt,0.02*peri,True)
            # print(len(approx))
            objCor = len(approx)
            x, y, w, h = cv2.boundingRect(approx)
            
            if y>=color_range[0][0] and y>=color_range[1][0] \
                and y+h<=color_range[2][0] and y<=color_range[2][0]:
                tangles.append((x, y, w, h))
                if color == color.black:
                    cv2.rectangle(imgOrigin,(x,y),(x+w,y+h),(100,210,255),2)
                    cv2.putText(imgOrigin,"black",
                                (x+(w//2)-10,y+(h//2)-10),cv2.FONT_HERSHEY_COMPLEX,0.39,
                                (0,0,0),1)
                else:
                    cv2.rectangle(imgOrigin,(x,y),(x+w,y+h),(255,221,51),2)
                    cv2.putText(imgOrigin,"white",
                                (x+(w//2)-10,y+(h//2)-10),cv2.FONT_HERSHEY_COMPLEX,0.39,
                                (255,255,255),1)
    return imgOrigin, tangles



class img2board:
    """
    所有坐标计数均从 1 开始
    """
    def __init__(self, ngrid:int = 15) -> None:
        """
        所有坐标计数均从 1 开始
        """
        self.ngrid = ngrid
        self.grid_size = (_grid_board_size[2][0] - _grid_board_size[0][0])/(self.ngrid-1)
        self.x_base = _grid_board_size[0][1]
        self.y_base = _grid_board_size[0][0]
        self.grid_size_origin = (_origin_grid_size[2][0] - _origin_grid_size[0][0])/(self.ngrid-1)
        self.x_origin_base = _origin_grid_size[0][1]
        self.y_origin_base = _origin_grid_size[0][0]

    def picture_to_coordinates(self, cod:RecTangles) -> list[tuple[int,int]]:
        """
        所有坐标计数均从 1 开始
        """
        allpos:list[tuple[int,int]] = []
        for pos in cod:
            x,y,w,h = pos
            x = x+w/2
            y = y+h/2
            # 四舍五入
            x_pos:int = round((x-self.x_base) / self.grid_size)
            y_pos:int = round((y-self.y_base) / self.grid_size)
            # print(x_pos, y_pos)
            allpos.append((x_pos+1, y_pos+1))
        return allpos
    
    def coordinate_to_picture(self, x:int, y:int) -> tuple[float, float]:
        """
        所有坐标计数均从 1 开始
        """
        x_pos:float = (x-1) * self.grid_size_origin + self.x_origin_base
        y_pos:float = (y-1) * self.grid_size_origin + self.y_origin_base
        return x_pos, y_pos



class ChessBoardRefresh:
    """
    用于管理和监控棋盘是否刷新的类。
    """
    def __init__(self, mycolor:color) -> None:
        self._mycolor = mycolor
        # 使用列表维护已有的数据点
        self._white:list[tuple[int,int]] = []
        self._black:list[tuple[int,int]] = []

    def check_refresh(self, whitenew:list[tuple[int,int]], 
                      blacknew:list[tuple[int,int]]) -> tuple[list[tuple[int,int]], list[tuple[int,int]]]:
        whiterefreshed:list[tuple[int,int]] = []  # 保存需要刷新的白色数据点
        blackrefreshed:list[tuple[int,int]] = []  # 保存需要刷新的黑色数据点
        for new in whitenew:
            if new not in self._white:
                whiterefreshed.append(new)
                self._white.append(new)
        for new in blacknew:
            if new not in self._black:
                blackrefreshed.append(new)
                self._black.append(new)
        # print(self._white, self._black)
        return whiterefreshed, blackrefreshed
            


class ChessRecognize:
    _white_range = [188, 230, 194, 222, 198, 244]
    _black_range = [0, 61, 0, 96, 0, 82]
    _waitTime = 20
    # 左上，右上，左下，右下 （坐标） 先纵坐标，再横坐标
    _grid_board_size  = _grid_board_size    # 棋盘的网格
    _whole_board_size = _whole_board_size   # 棋盘的外圈
    def __init__(self, board_size:int = 15, mycolor:color = color.black) -> None:
        self.board_size = board_size
        # TODO
        self.mycolor:color = mycolor    # 我对应的颜色
        self.monitor = ChessBoardRefresh(mycolor=self.mycolor)

    def chess_from_img(self, img:cv2.typing.MatLike) \
        -> tuple[list[tuple[int,int]], list[tuple[int,int]]] | tuple[None, None]:
        if img is not None:
            # Attention!
            img = cv2.resize(img, (img.shape[1]//3, img.shape[0]//3))
            # cv2.imwrite(r"D:\Programme\python\ScreenPlayers\backgammon\mygobang\doc\img\resize.png",img)
            imgWhite, imgBlack = self._img_bitwise(img)
            whiteCountor,whitetangles= getContours(img, imgWhite, color.white, _whole_board_size)
            blackCountor,blacktangles= getContours(whiteCountor, imgBlack, color.black, _whole_board_size)
            # print(whitetangles, blacktangles)
            whitetangles = img2board(self.board_size).picture_to_coordinates(whitetangles)
            blacktangles = img2board(self.board_size).picture_to_coordinates(blacktangles)
            whitenew, blacknew = self.monitor.check_refresh(whitetangles, blacktangles)
            cv2.imshow("img competition",blackCountor)
            if len(whitenew) + len(blacknew) != 0:
                # need refresh
                print("current board: white=", whitetangles, " black=", blacktangles)
                print("added chess: white=", whitenew, " black=", blacknew)

                # cv2.imshow("imgWhite Image",whiteCountor)
                cv2.waitKey(self._waitTime)     # 等待20ms
                return whitenew, blacknew
            else:
                cv2.waitKey(self._waitTime)     # 等待20ms
                return None, None
        else:
            raise RuntimeError("img not found! please check your path.")
        
    def _img_bitwise(self, img:cv2.typing.MatLike):
        """
        计算出图像白棋和黑棋的图像用于判断
        """
        imgWhite = self._img_bitwise_white(img=img)
        imgWhite = cv2.cvtColor(imgWhite, cv2.COLOR_BGR2GRAY)
        imgBlack = self._img_bitwise_black(img=img)
        imgBlack = cv2.cvtColor(imgBlack, cv2.COLOR_BGR2GRAY)
        return imgWhite, imgBlack

    def _img_bitwise_white(self, img:cv2.typing.MatLike):
        mask_white = self._load_mask_from_list(img, self._white_range)
        return cv2.bitwise_and(img,img,mask=mask_white)

    def _img_bitwise_black(self, img:cv2.typing.MatLike):
        mask_black = self._load_mask_from_list(img, self._black_range)
        white = np.full_like(img, 255)
        return  np.where(mask_black[:, :, None] == 255, img, white)

    def _load_mask_from_list(self, img:cv2.typing.MatLike, ls:list) -> cv2.typing.MatLike:
        assert len(ls) == 6, "length of list error, we need a list having 6 elements."
        lower = np.array([ls[0],ls[2],ls[4]])
        upper = np.array([ls[1],ls[3],ls[5]])
        return cv2.inRange(img,lower,upper)
    


if __name__ == "__main__":
    chess = ChessRecognize()
    img = cv2.imread(r"doc/screenshot2.png")
    if img is None:
        raise RuntimeError("error.")
    while True:
        chess.chess_from_img(img)