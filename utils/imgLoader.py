import cv2
from pathlib import Path

_default_dir = r"doc/img"
_dafault_format = "png"
class imgSaver:
    def __init__(self, save_dir:str=_default_dir):
        """
        :param (str) save_dir: 所有文件的保存文件夹
        """
        self.save_dir = Path(save_dir)
        # 自动创建保存数据的文件夹，如果不存在的话
        self.save_dir.mkdir(exist_ok=True)
        # 寻找当前文件夹下最大的编号，防止覆盖之前的记录
        self.file_counter = self._get_next_counter()

    def _get_next_counter(self):
        """检查目录，找出接下来应该从几开始编号"""
        existing_files = [f.stem for f in self.save_dir.glob("*."+_dafault_format)]
        
        # 过滤出纯数字的文件名
        existing_numbers = []
        for name in existing_files:
            if name.isdigit():
                existing_numbers.append(int(name))
                
        # 如果文件夹是空的，从 1 开始；否则从最大值 + 1 开始
        return max(existing_numbers) + 1 if existing_numbers else 1

    def save_img(self, img:cv2.typing.MatLike):
        """将传入的图片保存为新的 png 文件"""
        file_name = f"{self.file_counter}."+_dafault_format
        file_path = self.save_dir / file_name
        
        try:
            cv2.imwrite(file_path, img)
            # print(f"[成功] 图片已保存至: {file_path}")
            
            # 计数器加 1，下一次就是新文件
            self.file_counter += 1
        except Exception as e:
            print(f"[错误] 保存图片失败: {e}")

class imgLoader:
    def __init__(self, save_dir:str = _default_dir):
        """
        :param (str) save_dir: 所有文件的保存文件夹
        """
        self.save_dir = Path(save_dir)
        # 自动创建保存数据的文件夹，如果不存在的话
        self.save_dir.mkdir(exist_ok=True)
        # 寻找当前文件夹下最大的编号，防止覆盖之前的记录
        self.file_counter = self._get_next_counter()
        self.dict = {}      # 注册空字典

    def _get_next_counter(self):
        """检查目录，找出最后一个文件"""
        existing_files = [f.stem for f in self.save_dir.glob("*."+_dafault_format)]
        
        # 过滤出纯数字的文件名
        existing_numbers = []
        for name in existing_files:
            if name.isdigit():
                existing_numbers.append(int(name))
        # 如果文件夹是空的，返回None；否则从最大值开始
        return max(existing_numbers)+1 if existing_numbers else None
    
    def load_img(self, specific_name:str|None = None) -> cv2.typing.MatLike :
        """
        :param (str|None) specific_name: 如果不需要按照文件名序号逐个加载，可以传递这个参数。
                注意传入的字符不需要包含完整的后缀名，直接用png格式存。
        """
        file_name = f"{self.file_counter}."+_dafault_format if specific_name is None \
                else f"{specific_name}."+_dafault_format
        file_path = self.save_dir / file_name
        img = cv2.imread(file_path)
        if img is None:
            raise RuntimeError("current path doesn't exist picture!")
        else:
            return img
        # print(self.dict)


if __name__ == "__main__":
    loader = imgLoader(r"D:\Programme\python\ScreenPlayers\backgammon\mygobang\doc")
    img = loader.load_img("resize")
    cv2.imshow("img", img)
    saver = imgSaver()
    saver.save_img(img)
    cv2.waitKey(0)