from typing import List, Optional, Union

class Node:
    """Узел синтаксического дерева регулярного выражения"""
    pass

class CharNode(Node):
    """Символ"""
    def __init__(self, char: str):
        self.char = char
    
    def __str__(self):
        return self.char

class ConcatNode(Node):
    """Конкатенация (a·b)"""
    def __init__(self, left: Node, right: Node):
        self.left = left
        self.right = right
    
    def __str__(self):
        return f"({self.left}{self.right})"

class UnionNode(Node):
    """Объединение (a+b)"""
    def __init__(self, left: Node, right: Node):
        self.left = left
        self.right = right
    
    def __str__(self):
        return f"({self.left}+{self.right})"

class StarNode(Node):
    """Звезда Клини (a*)"""
    def __init__(self, child: Node):
        self.child = child
    
    def __str__(self):
        return f"({self.child}*)"

class Parser:
    """Парсер регулярных выражений"""
    def __init__(self, regex: str):
        self.regex = regex.replace(' ', '')  # убираем пробелы
        self.pos = 0
    
    def parse(self) -> Node:
        """Основной метод парсинга"""
        return self._parse_union()
    
    def _parse_union(self) -> Node:
        """Парсинг объединения (самый низкий приоритет)"""
        node = self._parse_concat()
        
        while self.pos < len(self.regex) and self.regex[self.pos] == '+':
            self.pos += 1  # пропускаем '+'
            right = self._parse_concat()
            node = UnionNode(node, right)
        
        return node
    
    def _parse_concat(self) -> Node:
        """Парсинг конкатенации"""
        node = self._parse_star()
        
        while self.pos < len(self.regex) and self.regex[self.pos] not in '+)':
            next_node = self._parse_star()
            node = ConcatNode(node, next_node)
        
        return node
    
    def _parse_star(self) -> Node:
        """Парсинг звезды Клини"""
        node = self._parse_atom()
        
        while self.pos < len(self.regex) and self.regex[self.pos] == '*':
            node = StarNode(node)
            self.pos += 1
        
        return node
    
    def _parse_atom(self) -> Node:
        """Парсинг атома (символ или выражение в скобках)"""
        if self.pos >= len(self.regex):
            raise ValueError("Неожиданный конец выражения")
        
        char = self.regex[self.pos]
        
        if char == '(':
            self.pos += 1
            node = self._parse_union()
            if self.pos >= len(self.regex) or self.regex[self.pos] != ')':
                raise ValueError("Ожидалась закрывающая скобка")
            self.pos += 1
            return node
        elif char in '+)*':
            raise ValueError(f"Неожиданный символ '{char}' на позиции {self.pos}")
        else:
            self.pos += 1
            return CharNode(char)

# Тест парсера
if __name__ == "__main__":
    test_regex = "(a+b)*abb"
    parser = Parser(test_regex)
    tree = parser.parse()
    print(f"Выражение: {test_regex}")
    print(f"Дерево: {tree}")