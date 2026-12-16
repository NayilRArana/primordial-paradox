"""Compile GML to JavaScript. Covers the GML this game uses and refuses anything else with a file and line.

Where the two languages differ the output calls a helper from runtime.js, so GML keeps its own meaning: comparisons
treat numbers closer than 0.00001 as equal, a number is true above 0.5, div truncates, and reading a missing variable
is an error. A name that is neither a local, a script function, an enum nor an instance variable becomes `$.name`, a
GameMaker built-in, and Compiler.builtins lists every one used so a missing one is found at build time.
"""

import json
import re


class GmlError(Exception):
    pass


TOKEN = re.compile(r"""
    (?P<space>[ \t\r\n\f]+|//[^\n]*|/\*.*?\*/|\#(?:region|endregion)[^\n]*)
  | (?P<macro>\#macro[^\n]*)
  | (?P<number>0x[0-9A-Fa-f]+|\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+)
  | (?P<string>"(?:\\.|[^"\\\n])*"|@"[^"]*"|@'[^']*')
  | (?P<name>[A-Za-z_]\w*)
  | (?P<op>\?\?=|\[\$|\[@|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||\^\^|\?\?|[-+*/%|&^]=|[-+*/%=<>!&|^~?:;,.(){}\[\]])
""", re.X | re.S)

RESERVED_JS = {"default", "new", "class", "const", "let", "in", "typeof", "void", "yield", "await", "super", "this",
               "import", "export", "extends", "instanceof", "null", "package", "private", "public", "arguments", "eval"}
WORD_OPS = {"and": "&&", "or": "||", "xor": "^^", "not": "!"}
# Lowest first. GML binds & | ^ tighter than comparisons, unlike JavaScript.
BINARY = [["??"], ["||", "^^"], ["&&"], ["==", "!=", "<", "<=", ">", ">=", "="], ["|"], ["^"], ["&"], ["<<", ">>"],
          ["+", "-"], ["*", "/", "div", "mod", "%"]]
ASSIGN = {"=", "+=", "-=", "*=", "/=", "%=", "|=", "&=", "^=", "??="}


class Token:
    __slots__ = ("kind", "text", "line")

    def __init__(self, kind, text, line):
        self.kind, self.text, self.line = kind, text, line


def lex(text, name):
    text = text.lstrip("\ufeff")
    out, at, line = [], 0, 1
    while at < len(text):
        m = TOKEN.match(text, at)
        if not m:
            raise GmlError(f"{name}:{line}: cannot read {text[at:at + 20]!r}")
        kind, part = m.lastgroup, m.group()
        if kind == "name" and part in WORD_OPS:
            kind, part = "op", WORD_OPS[part]
        elif kind == "name" and part in ("div", "mod"):
            kind = "op"
        if kind != "space":
            out.append(Token(kind, part, line))
        line += part.count("\n")
        at = m.end()
    out.append(Token("end", "", line))
    return out


class Compiler:
    """Feed every file to scan() first, so names resolve across files, then compile each."""

    def __init__(self):
        self.macros, self.enums, self.functions, self.instance = {}, {}, set(), set()
        self.builtins = {}
        self.files = {}

    def scan(self, name, text, is_event=False):
        tokens = lex(text, name)
        kept, depth = [], 0
        for i, t in enumerate(tokens):
            if t.kind == "macro":
                m = re.match(r"#macro\s+(\w+)\s*(.*)", t.text, re.S)
                self.macros[m[1]] = re.sub(r"\s*//.*$", "", m[2])
                continue
            kept.append(t)
            depth += (t.text == "{") - (t.text == "}") if t.kind == "op" else 0
            if t.text == "function" and depth == 0 and tokens[i + 1].kind == "name":
                self.functions.add(tokens[i + 1].text)
            if t.text == "enum":
                self.enums.setdefault(tokens[i + 1].text, None)
            # An event assigning a plain name at statement level makes an instance variable.
            if is_event and t.kind == "name" and tokens[i + 1].text == "=" \
                    and (i == 0 or tokens[i - 1].text in ";{}"):
                self.instance.add(t.text)
        self.files[name] = kept

    def compile(self, name, is_event=False):
        return Parser(self, name, self.files[name]).program(is_event)


class Parser:
    def __init__(self, compiler, name, tokens):
        self.c, self.name, self.tokens, self.at = compiler, name, tokens, 0
        self.scopes = []

    # -- reading tokens

    @property
    def token(self):
        return self.tokens[self.at]

    def fail(self, what):
        raise GmlError(f"{self.name}:{self.token.line}: {what}, found {self.token.text!r}")

    def next(self):
        self.at += 1
        return self.tokens[self.at - 1]

    def peek(self, *texts):
        return self.token.kind in ("op", "name") and self.token.text in texts

    def take(self, *texts):
        if self.peek(*texts):
            return self.next().text
        return None

    def need(self, text):
        if not self.take(text):
            self.fail(f"expected {text!r}")

    def need_name(self):
        if self.token.kind != "name":
            self.fail("expected a name")
        return self.next().text

    # -- statements

    def program(self, is_event):
        """A script becomes declarations. An event becomes the body of `function (self)`."""
        self.scopes.append(set())
        out = []
        while self.token.kind != "end":
            out.append(self.statement())
        self.scopes.pop()
        return "\n".join(filter(None, out))

    def block(self):
        if self.peek("{"):
            self.next()
            out = []
            while not self.take("}"):
                if self.token.kind == "end":
                    self.fail("expected '}'")
                out.append(self.statement())
            return "{\n" + "\n".join(filter(None, out)) + "\n}"
        return "{ " + self.statement() + " }"

    def condition(self):
        """`(x)` or bare `x` after if, while, until and repeat."""
        return self.expression()

    def truth(self, code):
        return f"$t({code})"

    def statement(self):
        t = self.token
        if t.kind == "op" and t.text == ";":
            self.next()
            return ""
        if t.kind == "op" and t.text == "{":
            return self.block()
        if t.kind == "name":
            handler = getattr(self, "st_" + t.text, None)
            if handler and not (t.text == "function" and self.tokens[self.at + 1].text == "("):
                self.next()
                return handler()
        out = self.simple()
        self.take(";")
        return out + ";"

    def simple(self):
        """An assignment, a call, or a step such as x++."""
        if self.peek("++", "--"):
            op = self.next().text
            return op + self.postfix()
        if self.take("var"):
            return self.var_list()
        target = self.postfix()
        if self.token.kind == "op" and self.token.text in ASSIGN:
            op = self.next().text
            return f"{target} {op} {self.expression()}"
        return target

    def var_list(self):
        parts = []
        while True:
            name = self.local(self.need_name())
            parts.append(name + (" = " + self.expression() if self.take("=") else " = undefined"))
            if not self.take(","):
                return "var " + ", ".join(parts)

    def local(self, name):
        self.scopes[-1].add(name)
        return self.js_name(name)

    @staticmethod
    def js_name(name):
        return name + "$" if name in RESERVED_JS else name

    def st_var(self):
        out = self.var_list()
        self.take(";")
        return out + ";"

    def st_if(self):
        cond = self.truth(self.condition())
        self.take("then")
        out = f"if ({cond}) {self.block()}"
        self.take(";")
        if self.take("else"):
            out += " else " + (self.statement() if self.peek("if") else self.block())
        return out

    def st_while(self):
        cond = self.truth(self.condition())
        return f"while ({cond}) {self.block()}"

    def st_do(self):
        body = self.block()
        self.need("until")
        cond = self.truth(self.condition())
        self.take(";")
        return f"do {body} while (!{cond});"

    def st_repeat(self):
        count = self.condition()
        i = f"$r{self.at}"
        return f"for (let {i} = $.round({count}); {i} > 0; {i}--) {self.block()}"

    def st_for(self):
        self.need("(")
        first = "" if self.peek(";") else self.simple()
        self.need(";")
        cond = "" if self.peek(";") else self.truth(self.expression())
        self.need(";")
        step = "" if self.peek(")") else self.simple()
        self.need(")")
        return f"for ({first}; {cond}; {step}) {self.block()}"

    def st_switch(self):
        value = self.condition()
        self.need("{")
        out = [f"switch ({value}) {{"]
        while not self.take("}"):
            if self.take("case"):
                out.append(f"case {self.expression()}:")
                self.need(":")
            elif self.take("default"):
                out.append("default:")
                self.need(":")
            else:
                out.append(self.statement())
        return "\n".join(out) + "\n}"

    def st_return(self):
        if self.peek(";", "}"):
            self.take(";")
            return "return undefined;"
        out = self.expression()
        self.take(";")
        return f"return {out};"

    def st_exit(self):
        self.take(";")
        return "return undefined;"

    def st_break(self):
        self.take(";")
        return "break;"

    def st_continue(self):
        self.take(";")
        return "continue;"

    def st_throw(self):
        out = self.expression()
        self.take(";")
        return f"throw {out};"

    def st_try(self):
        out = "try " + self.block()
        if self.take("catch"):
            self.need("(")
            name = self.local(self.need_name())
            self.need(")")
            out += f" catch ($e) {{ var {name} = $caught($e); {self.block()} }}"
        if self.take("finally"):
            out += " finally " + self.block()
        return out

    def st_enum(self):
        name = self.need_name()
        self.need("{")
        parts, value = [], "0"
        while not self.take("}"):
            member = self.need_name()
            if self.take("="):
                value = self.expression()
            parts.append(f"{member}: {value}")
            value = f"({value}) + 1"
            self.take(",")
        return f"var {name} = {{ {', '.join(parts)} }};"

    def st_function(self):
        name = self.need_name()
        return f"function {name}{self.function_rest()}"

    def function_rest(self):
        self.scopes.append(set())
        self.need("(")
        params = []
        while not self.take(")"):
            name = self.local(self.need_name())
            params.append(name + (" = " + self.expression() if self.take("=") else ""))
            self.take(",")
        if not self.peek("{"):
            self.fail("expected a function body")
        body = self.block()
        self.scopes.pop()
        return f"({', '.join(params)}) {body}"

    # -- expressions

    def expression(self):
        cond = self.binary(0)
        if self.take("?"):
            yes = self.expression()
            self.need(":")
            return f"({self.truth(cond)} ? {yes} : {self.expression()})"
        return cond

    def binary(self, level):
        if level == len(BINARY):
            return self.unary()
        left = self.binary(level + 1)
        while self.token.kind == "op" and self.token.text in BINARY[level]:
            op = self.next().text
            left = self.join(op, left, self.binary(level + 1))
        return left

    def join(self, op, a, b):
        if op in ("==", "="):
            return f"$eq({a}, {b})"
        if op == "!=":
            return f"!$eq({a}, {b})"
        if op in ("<", ">"):
            return f"$lt({a}, {b})" if op == "<" else f"$lt({b}, {a})"
        if op in ("<=", ">="):
            return f"!$lt({b}, {a})" if op == "<=" else f"!$lt({a}, {b})"
        if op in ("&&", "||"):
            return f"({self.truth(a)} {op} {self.truth(b)})"
        if op == "^^":
            return f"({self.truth(a)} !== {self.truth(b)})"
        if op == "div":
            return f"$div({a}, {b})"
        if op in ("mod", "%"):
            return f"({a} % {b})"
        if op == "+":
            return f"$add({a}, {b})"
        return f"({a} {op} {b})"

    def unary(self):
        if self.take("!"):
            return f"!{self.truth(self.unary())}"
        if self.peek("-", "+", "~"):
            op = self.next().text
            return f"({op}{self.unary()})"
        if self.peek("++", "--"):
            return f"({self.next().text}{self.unary()})"
        return self.postfix()

    def postfix(self):
        out = self.primary()
        while self.token.kind == "op":
            if self.take("."):
                out += "." + self.need_name()
            elif self.take("[$"):
                out += f"[{self.expression()}]"
                self.need("]")
            elif self.take("[", "[@"):
                out += f"[{self.expression()}]"
                while self.take(","):
                    out += f"[{self.expression()}]"
                self.need("]")
            elif self.take("("):
                out += f"({', '.join(self.items(')'))})"
            elif self.peek("++", "--"):
                out += self.next().text
            else:
                break
        return out

    def items(self, close):
        out = []
        while not self.take(close):
            out.append(self.expression())
            if not self.take(",") and not self.peek(close):
                self.fail(f"expected ',' or {close!r}")
        return out

    def primary(self):
        t = self.next()
        if t.kind == "number":
            return t.text
        if t.kind == "string":
            return json.dumps(t.text[2:-1]) if t.text[0] == "@" else t.text
        if t.kind == "op" and t.text == "(":
            out = self.expression()
            self.need(")")
            return f"({out})"
        if t.kind == "op" and t.text == "[":
            return f"[{', '.join(self.items(']'))}]"
        if t.kind == "op" and t.text == "{":
            return self.struct()
        if t.kind == "name":
            if t.text == "function":
                return f"(function {self.function_rest()})"
            return self.name_of(t)
        self.at -= 1
        return self.fail("expected a value")

    def struct(self):
        parts = []
        while not self.take("}"):
            if self.token.kind == "string":
                key = self.next().text
            else:
                key = self.need_name()
            # { name } is short for { name: name }
            value = self.expression() if self.take(":") else self.name_of(Token("name", key, self.token.line))
            parts.append(f"{key}: {value}")
            if not self.take(",") and not self.peek("}"):
                self.fail("expected ',' or '}'")
        return "({ " + ", ".join(parts) + " })"

    def name_of(self, t):
        name = t.text
        if name in ("true", "false", "undefined"):
            return name
        if any(name in s for s in self.scopes):
            return self.js_name(name)
        if name in self.c.macros:
            sub = Parser(self.c, f"{self.name}:{t.line} macro {name}", lex(self.c.macros[name], name))
            out = sub.expression()
            if sub.token.kind != "end":
                sub.fail("the macro is not one value")
            return f"({out})"
        if name in self.c.functions or name in self.c.enums:
            return name
        if name == "global":
            return "$global"
        if name in self.c.instance:
            return f"self.{name}"
        self.c.builtins.setdefault(name, f"{self.name}:{t.line}")
        return f"$.{name}"
