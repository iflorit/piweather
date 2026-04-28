from abc import ABC, abstractmethod

from PIL.Image import Image


class Display(ABC):
    @abstractmethod
    def show(self, image: Image) -> None: ...

    @abstractmethod
    def set_brightness(self, value: float) -> None: ...

    @abstractmethod
    def close(self) -> None: ...
