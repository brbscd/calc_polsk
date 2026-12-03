import pytest

from main import (
    Deykstra,
    ParseError,
    RPNCalculator,
    Token,
    TokenizeError,
    Tokenizer,
    calculate,
    to_rpn_string,
)


class TestTokenizer:
    def test_simple_numbers(self):
        tokens = Tokenizer("12 + 3").tokenize()
        assert [(t.value, t.is_number) for t in tokens] == [
            ("12", True), ("+", False), ("3", True),
        ]

    def test_float(self):
        tokens = Tokenizer("3.14*2").tokenize()
        assert tokens[0].value == "3.14"

    def test_whitespace_ignored(self):
        tokens = Tokenizer("  1   +   2  ").tokenize()
        assert len(tokens) == 3

    def test_unknown_char(self):
        with pytest.raises(TokenizeError):
            Tokenizer("1 $ 2").tokenize()

    def test_invalid_number(self):
        with pytest.raises(TokenizeError):
            Tokenizer("1..2").tokenize()



class TestShuntingYard:
    @pytest.mark.parametrize(
        "expr, expected",
        [
            ("1 + 2", ["1", "2", "+"]),
            ("1 + 2 * 3", ["1", "2", "3", "*", "+"]),
            ("(1 + 2) * 3", ["1", "2", "+", "3", "*"]),
            ("2 ^ 3 ^ 2", ["2", "3", "2", "^", "^"]),
            ("10 - 4 - 3", ["10", "4", "-", "3", "-"]),
            ("8 / 4 / 2", ["8", "4", "/", "2", "/"]),
            ("-5 + 3", ["0", "5", "-", "3", "+"]),
            ("3 * -2", ["3", "0", "2", "-", "*"]),
            ("((1))", ["1"]),
        ],
    )
    def test_to_rpn(self, expr, expected):
        assert to_rpn_string(expr) == expected

    def test_unbalanced_open(self):
        with pytest.raises(ParseError):
            Deykstra(Tokenizer("(1 + 2").tokenize()).to_rpn()

    def test_unbalanced_close(self):
        with pytest.raises(ParseError):
            Deykstra(Tokenizer("1 + 2)").tokenize()).to_rpn()



class TestRPNCalculator:
    def _eval(self, expr: str) -> float:
        return calculate(expr)

    @pytest.mark.parametrize(
        "expr, expected",
        [
            ("1 + 2", 3),
            ("1 + 2 * 3", 7),
            ("(1 + 2) * 3", 9),
            ("10 - 4 - 3", 3),
            ("2 ^ 3", 8),
            ("2 ^ 3 ^ 2", 512),
            ("8 / 4 / 2", 1),
            ("2 + 3 * 4 ^ 2", 50),
            ("-5 + 3", -2),
            ("3 * -2", -6),
            ("2.5 + 2.5", 5.0),
            ("0 - 10", -10),
        ],
    )
    def test_calculate(self, expr, expected):
        assert self._eval(expr) == pytest.approx(expected)

    def test_empty_expression(self):
        with pytest.raises(ParseError):
            self._eval("")

    def test_not_enough_operands(self):
        with pytest.raises(ParseError):
            RPNCalculator([Token("+", is_number=False)]).evaluate()

    def test_extra_operands(self):
        rpn = [Token("1", True), Token("2", True)]
        with pytest.raises(ParseError):
            RPNCalculator(rpn).evaluate()

    def test_negative_power(self):
        assert self._eval("2 ^ -1") == pytest.approx(0.5)

    def test_non_integer_power_rejected(self):
        with pytest.raises(ParseError):
            self._eval("2 ^ 0.5")