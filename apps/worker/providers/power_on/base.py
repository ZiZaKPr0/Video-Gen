from abc import ABC, abstractmethod


class PowerOnProvider(ABC):
    @abstractmethod
    def power_on(self) -> None:
        raise NotImplementedError
