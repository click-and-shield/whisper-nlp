from typing import NewType, TypeVar

Bit = NewType('Bit', int) # a bit is either 0 or 1
Int64 = NewType('Int64', int)
Int16 = NewType('Int16', int)
Char = NewType('Char', str)
Byte = NewType('Byte', int)
Vector = list[Bit]
T = TypeVar("T")
