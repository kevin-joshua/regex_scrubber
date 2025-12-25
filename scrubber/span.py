from dataclasses import dataclass

@dataclass(frozen=True)
class Span:
    type: str
    start: int
    end: int
    confidence: float

    def length(self) -> int:
        return self.end - self.start
