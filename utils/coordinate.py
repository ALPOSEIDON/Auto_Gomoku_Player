from typing import Tuple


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