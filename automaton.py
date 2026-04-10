from dataclasses import dataclass
from typing import Set, Dict, List, Optional, Tuple

@dataclass
class State:
    """Состояние автомата"""
    id: int
    is_start: bool = False
    is_accept: bool = False
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        return isinstance(other, State) and self.id == other.id

class NFA:
    """Недетерминированный конечный автомат"""
    def __init__(self):
        self.states: Set[State] = set()
        self.transitions: Dict[Tuple[State, str], Set[State]] = {}
        self.alphabet: Set[str] = set()
        self.start_state: Optional[State] = None
        self.accept_states: Set[State] = set()
    
    def add_state(self, state: State):
        self.states.add(state)
    
    def add_transition(self, from_state: State, symbol: str, to_state: State):
        if symbol != 'λ':  # λ - пустой символ
            self.alphabet.add(symbol)
        key = (from_state, symbol)
        if key not in self.transitions:
            self.transitions[key] = set()
        self.transitions[key].add(to_state)
    
    def get_transitions(self, from_state: State, symbol: str) -> Set[State]:
        return self.transitions.get((from_state, symbol), set())
    
    def set_start(self, state: State):
        self.start_state = state
        state.is_start = True
    
    def set_accept(self, state: State):
        self.accept_states.add(state)
        state.is_accept = True
    
    def __str__(self):
        result = f"НКА:\nСостояния: {[s.id for s in self.states]}\n"
        result += f"Начальное: {self.start_state.id if self.start_state else 'None'}\n"
        result += f"Допускающие: {[s.id for s in self.accept_states]}\n"
        result += "Переходы:\n"
        for (state, symbol), targets in self.transitions.items():
            result += f"  {state.id} --{symbol}--> {[t.id for t in targets]}\n"
        return result

class DFA:
    """Детерминированный конечный автомат"""
    def __init__(self):
        self.states: Set[State] = set()
        self.transitions: Dict[Tuple[State, str], State] = {}
        self.alphabet: Set[str] = set()
        self.start_state: Optional[State] = None
        self.accept_states: Set[State] = set()
    
    def add_state(self, state: State):
        self.states.add(state)
    
    def add_transition(self, from_state: State, symbol: str, to_state: State):
        self.alphabet.add(symbol)
        self.transitions[(from_state, symbol)] = to_state
    
    def get_transition(self, from_state: State, symbol: str) -> Optional[State]:
        return self.transitions.get((from_state, symbol))
    
    def set_start(self, state: State):
        self.start_state = state
        state.is_start = True
    
    def set_accept(self, state: State):
        self.accept_states.add(state)
        state.is_accept = True
        
    def get_transitions(self, from_state: State, symbol: str) -> Set[State]:
        """Возвращает все состояния, достижимые из from_state по символу symbol"""
        return self.transitions.get((from_state, symbol), set())
    
    def __str__(self):
        result = f"ДКА:\nСостояния: {[s.id for s in self.states]}\n"
        result += f"Начальное: {self.start_state.id if self.start_state else 'None'}\n"
        result += f"Допускающие: {[s.id for s in self.accept_states]}\n"
        result += "Переходы:\n"
        for (state, symbol), target in self.transitions.items():
            result += f"  {state.id} --{symbol}--> {target.id}\n"
        return result