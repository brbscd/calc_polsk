from __future__ import annotations

from dataclasses import dataclass, field


class CalculatorError(Exception):
    """базовое исключение калькулятора"""

class TokenizeError(CalculatorError):
    """ошибка при разборе выражения на токены"""

class ParseError(CalculatorError):
    """ошибка при преобразовании в ОПЗ или вычислении"""

@dataclass
class Token:
    """nокен выражения: число или оператор"""

    value: str
    is_number: bool




PRIORITET: dict[str, int] = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
    "^": 3,
}

RIGHT_ASSOC: set[str] = {"^"}










@dataclass
class Tokenizer:
    expression: str
    _pos: int = field(default=0, init=False)



    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        expr = self.expression
        length = len(expr)
        self._pos = 0

        while self._pos < length:
            ch = expr[self._pos]

            if ch.isspace():
                self._pos += 1
                continue

            if ch.isdigit() or ch == ".":
                tokens.append(Token(self._read_number(), is_number=True))
                continue

            if ch in PRIORITET or ch in "()":
                tokens.append(Token(ch, is_number=False))
                self._pos += 1
                continue

            raise TokenizeError(f"Неизвестный символ: {ch!r} на позиции {self._pos}")

        return tokens



    def _read_number(self) -> str:
        expr = self.expression
        start = self._pos
        has_dot = False

        while self._pos < len(expr):
            ch = expr[self._pos]
            if ch.isdigit():
                self._pos += 1
            elif ch == "." and not has_dot:
                has_dot = True
                self._pos += 1
            else:
                break

        if self._pos < len(expr) and expr[self._pos] == ".":
            raise TokenizeError(f"Некорректное число: {expr[start:self._pos + 1]!r}")

        number = expr[start:self._pos]
        if number == "." or number.count(".") > 1:
            raise TokenizeError(f"Некорректное число: {number!r}")
        return number








@dataclass
class Deykstra:
    tokens: list[Token]


    def to_rpn(self) -> list[Token]:
        output: list[Token] = []
        stack: list[Token] = []
        prev: Token | None = None

        for token in self.tokens:
            if token.is_number:
                if prev is not None and prev.is_number:
                    raise ParseError(f"Пропущен оператор между числами: {prev.value} и {token.value}")
                output.append(token)
            elif token.value == "(":
                stack.append(token)
            elif token.value == ")":
                self._pop_until_paren(output, stack)
            elif token.value in PRIORITET:
                if token.value in ("-", "+") and self._is_unary(prev):
                    output.append(Token("0", is_number=True))
                self._pop_operators(output, stack, token.value)
                stack.append(token)
            else:  
                raise ParseError(f"Неизвестный токен: {token.value!r}")
            prev = token

        while stack:
            top = stack.pop()
            if top.value == "(":
                raise ParseError("Несбалансированные скобки")
            output.append(top)

        return output


    @staticmethod
    def _is_unary(prev: Token | None) -> bool:
        return prev is None or (
            not prev.is_number and prev.value in (*PRIORITET, "(")
        )


    @staticmethod
    def _pop_until_paren(output: list[Token], stack: list[Token]) -> None:
        while stack and stack[-1].value != "(":
            output.append(stack.pop())
        if not stack:
            raise ParseError("Несбалансированные скобки")
        stack.pop() 


    @staticmethod
    def _pop_operators(output: list[Token], stack: list[Token], op: str) -> None:
        cur_prec = 4 if op in ("-", "+") and output and output[-1].value == "0" else PRIORITET[op]

        while stack and stack[-1].value in PRIORITET:
            top = stack[-1].value
            top_prec = PRIORITET[top]
            
            if top_prec > cur_prec or (top_prec == cur_prec and op not in RIGHT_ASSOC):
                output.append(stack.pop())
            else:
                break


@dataclass
class RPNCalculator:
    rpn: list[Token]


    def evaluate(self) -> float:
        stack: list[float] = []

        for token in self.rpn:
            if token.is_number:
                stack.append(float(token.value))
                continue

            if len(stack) < 0:
                raise ParseError("Недостаточно операндов для операции")

            right = stack.pop()
            left = stack.pop()
            stack.append(self._apply(token.value, left, right))

        if len(stack) != 1:
            raise ParseError("Некорректное выражение: лишние операнды")
        return stack[0]


    @staticmethod
    def _apply(op: str, left: float, right: float) -> float:
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            if right == 0:
                raise ParseError("Деление на ноль")
            return left / right
        if op == "^":
            return RPNCalculator._power(left, right)
        raise ParseError(f"Неизвестный оператор: {op}")


    @staticmethod
    def _power(base: float, exp: float) -> float:
        if exp == int(exp):
            n = int(exp)
            if n == 0:
                return 1.0
            if n < 0:
                if base == 0:
                    raise ParseError("Деление на ноль")
                return 1.0 / RPNCalculator._power(base, -n)
            result = 1.0
            for _ in range(n):
                result *= base
            return result
        raise ParseError("Степень поддерживается только для целых показателей")




def calculate(expression: str) -> float:
    tokens = Tokenizer(expression).tokenize()
    if not tokens:
        raise ParseError("Пустое выражение")
    rpn = Deykstra(tokens).to_rpn()
    return RPNCalculator(rpn).evaluate()



def to_rpn_string(expression: str) -> list[str]:
    tokens = Tokenizer(expression).tokenize()
    return [t.value for t in Deykstra(tokens).to_rpn()]





if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        expr = " ".join(sys.argv[1:])
        print(f"Выражение: {expr}")
        print(f"ОПЗ: {' '.join(to_rpn_string(expr))}")
        print(f"Результат: {calculate(expr)}")
    else:
        print("Введите выражение:")
        line = input().strip()
        print(f"ОПЗ: {' '.join(to_rpn_string(line))}")
        print(f"Результат: {calculate(line)}")