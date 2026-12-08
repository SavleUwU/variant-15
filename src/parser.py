"""Разбор учебного конфигурационного языка варианта 15."""

import math
import operator

import pyparsing as pp


def grammar():
    """Создать грамматику с отдельной таблицей констант для одного файла."""
    constants = {}
    name = pp.Word(pp.alphas)
    decimal = pp.Regex(r"[+-]?[0-9]+\.[0-9]+").set_parse_action(
        lambda t: float(t[0])
    )
    string = pp.QuotedString("'", convert_whitespace_escapes=False)
    value = pp.Forward()
    expression = pp.Forward()
    symbol = pp.Suppress

    def lookup(source, loc, tokens):
        key = tokens[0]
        if key not in constants:
            raise pp.ParseFatalException(source, loc, f"Неизвестное имя {key}")
        return [constants[key]]

    def root(source, loc, tokens):
        try:
            return math.sqrt(tokens[0])
        except (ValueError, TypeError):
            raise pp.ParseFatalException(source, loc, "sqrt требует число ≥ 0")

    numeric = pp.Regex(r"[+-]?[0-9]+(?:\.[0-9]+)?").set_parse_action(
        lambda t: float(t[0])
    )
    parens = symbol("(") + expression + symbol(")")
    sqrt = (symbol(pp.Keyword("sqrt")) + parens).set_parse_action(root)
    atom = sqrt | numeric | name.copy().set_parse_action(lookup) | parens
    expression <<= (atom + pp.ZeroOrMore(pp.one_of("+ -") + atom))
    expression.set_parse_action(calculate)
    computed = symbol("![") + expression + symbol("]")
    value <<= decimal | string | computed | array(value) | table(name, value)
    head = symbol(pp.Keyword("set")) + name + symbol("=")
    assign = head + value + symbol(";")
    assign.set_parse_action(lambda t: constants.update([(t[0], t[1])]))
    return (pp.ZeroOrMore(assign.suppress()) + value).ignore(
        pp.Regex(r"/#(?s:.*?)#/")
    )


def calculate(source, loc, tokens):
    """Вычислить цепочку сложений и вычитаний слева направо."""
    result = tokens[0]
    operations = {"+": operator.add, "-": operator.sub}
    for op, right in zip(tokens[1::2], tokens[2::2]):
        if not isinstance(result, float) or not isinstance(right, float):
            raise pp.ParseFatalException(source, loc, "Ожидались числа")
        result = operations[op](result, right)
    return [result]


def array(value):
    """Собрать список, сохранив вложенные списки как отдельные элементы."""
    items = pp.Opt(pp.DelimitedList(value))
    return (pp.Suppress("({") + items + pp.Suppress("})")).set_parse_action(
        lambda t: [t.as_list()]
    )


def table(name, value):
    """Собрать словарь из пар ключа и значения."""
    pair = pp.Group(name + pp.Suppress("=>") + value)
    fields = pp.Opt(pp.DelimitedList(pair))
    return (pp.Suppress("table") + pp.Suppress("(") + fields
            + pp.Suppress(")")).set_parse_action(lambda t: [dict(t.as_list())])


def translate(source):
    """Прочитать все объявления и вернуть корневое значение документа."""
    return grammar().parse_string(source, parse_all=True)[0]
