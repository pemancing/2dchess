# piece.py

class Piece:
    def __init__(self, row, col, color, ptype):
        self.row = row
        self.col = col
        self.color = color
        self.type = ptype
        self.id = self.color + self.type

    def __repr__(self):
        return self.id