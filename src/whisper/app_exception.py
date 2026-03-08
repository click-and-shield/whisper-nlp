

class AppException(Exception):
    """Base class for exceptions raised by the application"""

    def __init__(self, message: str, fatal: bool=False, unexpected: bool=False) -> None:
        super().__init__(message)
        self.fatal = fatal
        self.unexpected = unexpected

    def __str__(self) -> str:
        return f"{self.__class__.__name__}: {self.args[0]}"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.args[0]}, fatal={self.fatal}, unexpected={self.unexpected})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, AppException):
            return False
        return self.args == other.args and self.fatal == other.fatal and self.unexpected == other.unexpected

    def __hash__(self) -> int:
        return hash((self.args, self.fatal, self.unexpected))

