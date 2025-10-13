"""
Simple Generic Examples - Python 3.12+ Syntax
Clean and modern way to write generics
"""

# ═══════════════════════════════════════════════════════════════
# GENERIC FUNCTION
# ═══════════════════════════════════════════════════════════════

def get_first[T](items: list[T]) -> T | None:
    """Get the first item from a list"""
    return items[0] if items else None


# Usage
print("Generic Function:")
print(get_first([1, 2, 3]))           # 1 (int)
print(get_first(["a", "b", "c"]))     # "a" (str)
print(get_first([]))                  # None


# ═══════════════════════════════════════════════════════════════
# GENERIC CLASS
# ═══════════════════════════════════════════════════════════════

class Box[T]:
    """A box that holds any type of item"""
    
    def __init__(self, item: T):
        self.item = item
    
    def get(self) -> T:
        return self.item
    
    def set(self, item: T) -> None:
        self.item = item


# Usage
print("\nGeneric Class:")
int_box = Box[int](42)
print(f"Int box: {int_box.get()}")    # 42

str_box = Box[str]("hello")
print(f"Str box: {str_box.get()}")    # hello


# ═══════════════════════════════════════════════════════════════
# MULTIPLE TYPE PARAMETERS
# ═══════════════════════════════════════════════════════════════

class Pair[K, V]:
    """Holds a key-value pair"""
    
    def __init__(self, key: K, value: V):
        self.key = key
        self.value = value


# Usage
print("\nMultiple Type Parameters:")
pair1 = Pair[str, int]("age", 25)
print(f"{pair1.key}: {pair1.value}")  # age: 25

pair2 = Pair[int, str](1, "first")
print(f"{pair2.key}: {pair2.value}")  # 1: first


# ═══════════════════════════════════════════════════════════════
# YOUR BASENODE EXAMPLE (SIMPLIFIED)
# ═══════════════════════════════════════════════════════════════

class BaseNode[TState, TResult]:
    """Base class for processing nodes"""
    
    def run(self, state: TState) -> TResult:
        raise NotImplementedError()


# Concrete implementation
class State:
    def __init__(self, data: str):
        self.data = data


class Result:
    def __init__(self, output: str):
        self.output = output


class UpperCaseNode(BaseNode[State, Result]):
    """Converts state data to uppercase"""
    
    def run(self, state: State) -> Result:
        return Result(state.data.upper())


# Usage
print("\nBaseNode Example:")
node = UpperCaseNode()
state = State("hello world")
result = node.run(state)
print(f"Result: {result.output}")  # HELLO WORLD