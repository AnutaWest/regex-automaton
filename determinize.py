from automaton import NFA, DFA, State
from typing import Set, Dict, List, Tuple, Optional

class Determinizer:
    """
    Преобразование НКА в ДКА методом построения подмножеств
    """
    
    def __init__(self):
        self.state_counter = 0
    
    def new_state(self) -> State:
        """Создает новое состояние с уникальным ID"""
        state = State(self.state_counter)
        self.state_counter += 1
        return state
    
    def epsilon_closure(self, nfa: NFA, states: Set[State]) -> Set[State]:
        """
        Вычисляет λ-замыкание для множества состояний
        """
        closure = set(states)
        stack = list(states)
        
        while stack:
            state = stack.pop()
            # Ищем все λ-переходы из текущего состояния
            epsilon_transitions = nfa.get_transitions(state, 'λ')
            for next_state in epsilon_transitions:
                if next_state not in closure:
                    closure.add(next_state)
                    stack.append(next_state)
        
        return closure
    
    def move(self, nfa: NFA, states: Set[State], symbol: str) -> Set[State]:
        """
        Вычисляет множество состояний, достижимых по данному символу
        """
        result = set()
        for state in states:
            transitions = nfa.get_transitions(state, symbol)
            result.update(transitions)
        return result
    
    def determinize(self, nfa: NFA) -> DFA:
        """
        Основной алгоритм детерминизации
        """
        dfa = DFA()
        self.state_counter = 0
        
        # Копируем алфавит
        dfa.alphabet = nfa.alphabet.copy()
        
        # Начальное состояние ДКА = λ-замыкание начального состояния НКА
        start_closure = self.epsilon_closure(nfa, {nfa.start_state})
        
        # Создаём начальное состояние ДКА
        dfa_start = self.new_state()
        dfa_start.is_start = True  # <-- ВАЖНО!
        
        # Проверяем, является ли оно допускающим
        if any(state.is_accept for state in start_closure):
            dfa_start.is_accept = True
        
        dfa.add_state(dfa_start)
        dfa.set_start(dfa_start)  # <-- ЯВНО УСТАНАВЛИВАЕМ!
        
        # Если начальное допускающее - тоже устанавливаем
        if dfa_start.is_accept:
            dfa.set_accept(dfa_start)
        
        # Очередь для обработки состояний ДКА
        state_queue: List[Tuple[State, Set[State]]] = [(dfa_start, start_closure)]
        processed = {frozenset(start_closure): dfa_start}
        
        while state_queue:
            current_dfa_state, current_nfa_states = state_queue.pop(0)
            
            # Для каждого символа алфавита
            for symbol in sorted(nfa.alphabet):
                # Вычисляем move по символу
                move_result = self.move(nfa, current_nfa_states, symbol)
                
                if not move_result:
                    continue  # нет перехода по этому символу
                
                # Вычисляем λ-замыкание от результата move
                closure = self.epsilon_closure(nfa, move_result)
                
                # Проверяем, есть ли уже такое состояние в ДКА
                closure_key = frozenset(closure)
                if closure_key in processed:
                    # Состояние уже существует
                    next_dfa_state = processed[closure_key]
                else:
                    # Создаём новое состояние ДКА
                    next_dfa_state = self.new_state()
                    
                    # Проверяем, является ли оно допускающим
                    if any(state.is_accept for state in closure):
                        next_dfa_state.is_accept = True
                        dfa.set_accept(next_dfa_state)  # <-- ЯВНО УСТАНАВЛИВАЕМ!
                    
                    dfa.add_state(next_dfa_state)
                    processed[closure_key] = next_dfa_state
                    state_queue.append((next_dfa_state, closure))
                
                # Добавляем переход в ДКА
                dfa.add_transition(current_dfa_state, symbol, next_dfa_state)
        
        return dfa