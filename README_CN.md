# 自动下五子棋脚本

## 环境配置：

- 去[KataGomo](https://github.com/hzyhhzy/KataGomo/releases)发布页下载它的模型

- 去[scrcpy](https://scrcpy-zh.cn/)网站下载安卓adb调试设备，并且确保手机打开开发者模式并且连接到电脑

- 使用venv创建虚拟运行环境：

```python
>>>cd your_workspace
>>>python -m venv .venv
>>>your_workspace\.venv\Scripts\activate
>>>pip install -r requirements.txt
```

- 激活环境后运行（直接双击.bat文件也可以，但是要自己改配置）

```python
(.venv) >>>python main.py
```

## 配置修改

- `engine_dir`：你下载的**KataGomo**模型的具体地址

- `engine_path`：你决定调用的模型

- `_default_dir`：你准备的保存截图图像的地址

- `chess_args`：棋盘参数，需要你自己手动测量：
  
  - 由于脚本对图像做了压缩（长宽各变为原来的1/3），第一个参数是压缩后棋盘网格的左上、右上、左下、右下的坐标，注意纵坐标在前
  
  - 第二个参数是压缩后希望识别的图像范围，因为程序有可能识别到棋盘之外的广告等，需要加以限制
  
  - 第三个参数是未经压缩的图像的网格的坐标，是为了让adb能够精确点击
  
  - 使用`colorrange.py`脚本加载截好的图片，然后拖动按钮使得图像中只有黑色或者白色的棋子

- `ChessPlayer`的输入参数：
  
  - `katagomo_cmd`：请自行参考**KataGomo**的说明文档，确定自己的启动参数
  
  - `adb_path`：adb调试工具所在的文件夹

- 
