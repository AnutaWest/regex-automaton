from automaton import DFA, State
from typing import Set, Dict, List, Tuple, Optional
from collections import deque

class Minimizer:
    """
    Минимизация ДКА алгоритмом Хопкрофта
    """
    
    def __init__(self):
        self.state_counter = 0
    
    def new_state(self) -> State:
        """Создает новое состояние с уникальным ID"""
        state = State(self.state_counter)
        self.state_counter += 1
        return state
    
    def minimize(self, dfa: DFA) -> DFA:
        """
        Минимизирует ДКА алгоритмом Хопкрофта
        """
        if not dfa.states:
            return DFA()
        
        # Шаг 1: Начальное разбиение на допускающие и недопускающие
        accept_states = dfa.accept_states
        non_accept_states = dfa.states - accept_states
        
        if not non_accept_states:  # Все состояния допускающие
            P = [accept_states]
        elif not accept_states:  # Нет допускающих
            P = [non_accept_states]
        else:
            P = [non_accept_states, accept_states]
        
        # Очередь для обработки разбиений
        queue = deque()
        
        # Добавляем начальные разбиения в очередь
        for symbol in dfa.alphabet:
            for class_set in P:
                queue.append((class_set, symbol))
        
        # Шаг 2: Итеративное разбиение классов
        while queue:
            current_set, symbol = queue.popleft()
            
            # Для каждого класса в текущем разбиении
            new_P = []
            for class_set in P:
                # Разбиваем класс по символу
                split_result = self._split(class_set, current_set, symbol, dfa)
                
                if len(split_result) > 1:  # Класс разбился
                    new_P.extend(split_result)
                    
                    # Добавляем новые классы в очередь
                    for new_class in split_result:
                        for sym in dfa.alphabet:
                            queue.append((new_class, sym))
                else:
                    new_P.append(class_set)
            
            P = new_P
        
        # Шаг 3: Строим новый ДКА по классам эквивалентности
        min_dfa = self._build_min_dfa(dfa, P)
        
        return min_dfa
    
    def _split(self, class_set: Set[State], splitter: Set[State], 
               symbol: str, dfa: DFA) -> List[Set[State]]:
        """
        Разбивает class_set на подклассы по переходу по symbol в splitter
        """
        # Группируем состояния по тому, куда ведёт переход по symbol
        groups = {}
        
        for state in class_set:
            target = dfa.get_transition(state, symbol)
            
            # Определяем, в каком классе splitter находится target
            key = None
            if target is None:
                key = "no_transition"
            else:
                for i, class_set_item in enumerate([splitter]):  # В реальном коде нужно передавать все классы
                    if target in splitter:
                        key = f"to_splitter_{id(splitter)}"
                    else:
                        key = f"to_other"
            
            if key not in groups:
                groups[key] = set()
            groups[key].add(state)
        
        return list(groups.values())
    
    def _build_min_dfa(self, dfa: DFA, classes: List[Set[State]]) -> DFA:
        """
        Строит новый ДКА по классам эквивалентности
        """
        min_dfa = DFA()
        min_dfa.alphabet = dfa.alphabet.copy()
        
        # Словарь для соответствия: класс -> новое состояние
        class_to_state = {}
        state_to_class = {}
        
        # Создаём состояния для каждого класса
        for i, class_set in enumerate(classes):
            state = self.new_state()
            class_to_state[frozenset(class_set)] = state
            min_dfa.add_state(state)
            
            # Помечаем начальное и допускающие
            if dfa.start_state in class_set:
                state.is_start = True
                min_dfa.set_start(state)
            
            if any(s in dfa.accept_states for s in class_set):
                state.is_accept = True
                min_dfa.set_accept(state)
        
        # Добавляем переходы
        for class_set in classes:
            from_state = class_to_state[frozenset(class_set)]
            
            # Берём любое состояние из класса для определения переходов
            representative = next(iter(class_set))
            
            for symbol in dfa.alphabet:
                target = dfa.get_transition(representative, symbol)
                if target is not None:
                    # Находим класс, содержащий target
                    for target_class in classes:
                        if target in target_class:
                            to_state = class_to_state[frozenset(target_class)]
                            min_dfa.add_transition(from_state, symbol, to_state)
                            break
        
        return min_dfa


def get_class_str(class_set: Set[State]) -> str:
    """Возвращает строковое представление класса"""
    return "{" + ",".join(str(s.id) for s in sorted(class_set, key=lambda s: s.id)) + "}"