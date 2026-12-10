import sys
from lark import Lark, Transformer, Tree
import lark
import os

#print(f"Python version: {sys.version}")
#print(f"Lark version: {lark.__version__}")

#  run/execute/interpret source code
def interpret(source_code):
    cst = parser.parse(source_code)
    ast = LambdaCalculusTransformer().transform(cst)
    if ast[0] == 'prog':
        # Handle multiple expressions separated by ;;
        results = []
        for expr in ast[1:]:
            result_ast = evaluate(expr)
            results.append(linearize(result_ast))
        return " ;; ".join(results)
    else:
        result_ast = evaluate(ast)
        result = linearize(result_ast)
        return result

# convert concrete syntax to CST
parser = Lark(open("grammar.lark").read(), parser='lalr')

# convert CST to AST
class LambdaCalculusTransformer(Transformer):
    def lam(self, args):
        name, body = args
        return ('lam', str(name), body)

    def app(self, args):
        return ('app', *args)

    def var(self, args):
        token, = args
        return ('var', str(token))

    def num(self, args):
        token, = args
        return ('num', float(token))

    def neg(self, args):
        exp, = args
        return ('neg', exp)

    def times(self, args):
        return ('times', *args)

    def plus(self, args):
        return ('plus', *args)

    def minus(self, args):
        return ('minus', *args)

    def leq(self, args):
        return ('leq', *args)

    def eq(self, args):
        return ('eq', *args)

    def ifexp(self, args):
        cond, then_exp, else_exp = args
        return ('if', cond, then_exp, else_exp)

    def let(self, args):
        name, value, body = args
        return ('let', str(name), value, body)

    def rec(self, args):
        name, value, body = args
        return ('rec', str(name), value, body)

    def fix(self, args):
        exp, = args
        return ('fix', exp)

    def prog(self, args):
        return ('prog', *args)

    def cons(self, args):
        return ('cons', *args)

    def nil(self, args):
        return ('nil',)

    def hd(self, args):
        exp, = args
        return ('hd', exp)

    def tl(self, args):
        exp, = args
        return ('tl', exp)

    def NAME(self, token):
        return str(token)

# reduce AST to normal form
def evaluate(tree):
    if tree[0] == 'app':
        e1 = evaluate(tree[1])
        if e1[0] == 'lam':
            body = e1[2]
            name = e1[1]
            arg = tree[2]
            rhs = substitute(body, name, arg)
            result = evaluate(rhs)
            pass
        else:
            result = ('app', e1, tree[2])
            pass
    elif tree[0] == 'neg':
        e = evaluate(tree[1])
        if e[0] == 'num':
            result = ('num', -e[1])
        else:
            result = ('neg', e)
    elif tree[0] == 'times':
        e1 = evaluate(tree[1])
        e2 = evaluate(tree[2])
        if e1[0] == 'num' and e2[0] == 'num':
            result = ('num', e1[1] * e2[1])
        else:
            result = ('times', e1, e2)
    elif tree[0] == 'plus':
        e1 = evaluate(tree[1])
        e2 = evaluate(tree[2])
        if e1[0] == 'num' and e2[0] == 'num':
            result = ('num', e1[1] + e2[1])
        else:
            result = ('plus', e1, e2)
    elif tree[0] == 'minus':
        e1 = evaluate(tree[1])
        e2 = evaluate(tree[2])
        if e1[0] == 'num' and e2[0] == 'num':
            result = ('num', e1[1] - e2[1])
        else:
            result = ('minus', e1, e2)
    elif tree[0] == 'leq':
        e1 = evaluate(tree[1])
        e2 = evaluate(tree[2])
        if e1[0] == 'num' and e2[0] == 'num':
            result = ('num', 1.0 if e1[1] <= e2[1] else 0.0)
        else:
            result = ('leq', e1, e2)
    elif tree[0] == 'eq':
        e1 = evaluate(tree[1])
        e2 = evaluate(tree[2])
        # Check structural equality using Python's tuple comparison
        result = ('num', 1.0 if e1 == e2 else 0.0)
    elif tree[0] == 'if':
        cond = evaluate(tree[1])
        if cond[0] == 'num':
            result = evaluate(tree[2]) if cond[1] != 0 else evaluate(tree[3])
        else:
            result = ('if', cond, tree[2], tree[3])
    elif tree[0] == 'let':
        # let x = e1 in e2 --> (\x.e2) e1
        name = tree[1]
        value = tree[2]
        body = tree[3]
        result = evaluate(('app', ('lam', name, body), value))
    elif tree[0] == 'rec':
        # letrec f = e1 in e2 --> let f = (fix (\f. e1)) in e2
        name = tree[1]
        value = tree[2]
        body = tree[3]
        fixed = ('fix', ('lam', name, value))
        result = evaluate(('let', name, fixed, body))
    elif tree[0] == 'fix':
        # fix F --> F (fix F)
        f = evaluate(tree[1])
        result = evaluate(('app', f, tree))
    elif tree[0] == 'cons':
        # cons is a constructor, evaluate both parts
        e1 = evaluate(tree[1])
        e2 = evaluate(tree[2])
        result = ('cons', e1, e2)
    elif tree[0] == 'hd':
        # hd (a:b) --> a
        e = evaluate(tree[1])
        if e[0] == 'cons':
            result = e[1]
        else:
            result = ('hd', e)
    elif tree[0] == 'tl':
        # tl (a:b) --> b
        e = evaluate(tree[1])
        if e[0] == 'cons':
            result = e[2]
        else:
            result = ('tl', e)
    else:
        result = tree
        pass
    return result

# generate a fresh name 
# needed eg for \y.x [y/x] --> \z.y where z is a fresh name)
class NameGenerator:
    def __init__(self):
        self.counter = 0

    def generate(self):
        self.counter += 1
        # user defined names start with lower case (see the grammar), thus 'Var' is fresh
        return 'Var' + str(self.counter)

name_generator = NameGenerator()

# for beta reduction (capture-avoiding substitution)
# 'replacement' for 'name' in 'tree'
def substitute(tree, name, replacement):
    # tree [replacement/name] = tree with all instances of 'name' replaced by 'replacement'
    if tree[0] == 'var':
        if tree[1] == name:
            return replacement # n [r/n] --> r
        else:
            return tree # x [r/n] --> x
    elif tree[0] == 'num':
        return tree # numbers don't contain variables
    elif tree[0] == 'lam':
        if tree[1] == name:
            return tree # \n.e [r/n] --> \n.e
        else:
            fresh_name = name_generator.generate()
            return ('lam', fresh_name, substitute(substitute(tree[2], tree[1], ('var', fresh_name)), name, replacement))
            # \x.e [r/n] --> (\fresh.(e[fresh/x])) [r/n]
    elif tree[0] == 'app':
        return ('app', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'neg':
        return ('neg', substitute(tree[1], name, replacement))
    elif tree[0] == 'times':
        return ('times', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'plus':
        return ('plus', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'minus':
        return ('minus', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'leq':
        return ('leq', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'eq':
        return ('eq', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'if':
        return ('if', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement), substitute(tree[3], name, replacement))
    elif tree[0] == 'let':
        if tree[1] == name:
            # let n = e1 in e2 [r/n] --> let n = e1[r/n] in e2
            return ('let', tree[1], substitute(tree[2], name, replacement), tree[3])
        else:
            fresh_name = name_generator.generate()
            # let x = e1 in e2 [r/n] --> let fresh = e1[r/n] in (e2[fresh/x])[r/n]
            return ('let', fresh_name, substitute(tree[2], name, replacement), substitute(substitute(tree[3], tree[1], ('var', fresh_name)), name, replacement))
    elif tree[0] == 'rec':
        if tree[1] == name:
            # letrec n = e1 in e2 [r/n] --> letrec n = e1[r/n] in e2
            return ('rec', tree[1], substitute(tree[2], name, replacement), tree[3])
        else:
            fresh_name = name_generator.generate()
            # letrec x = e1 in e2 [r/n] --> letrec fresh = e1[r/n] in (e2[fresh/x])[r/n]
            return ('rec', fresh_name, substitute(tree[2], name, replacement), substitute(substitute(tree[3], tree[1], ('var', fresh_name)), name, replacement))
    elif tree[0] == 'fix':
        # fix (\x. e) [r/n] --> if x == n then fix (\x. e) else fix (\x. e[r/n])
        if tree[1][0] == 'lam' and tree[1][1] == name:
            # The fix binds the variable we're substituting, so don't substitute inside
            return tree
        else:
            return ('fix', substitute(tree[1], name, replacement))
    elif tree[0] == 'cons':
        return ('cons', substitute(tree[1], name, replacement), substitute(tree[2], name, replacement))
    elif tree[0] == 'nil':
        return tree  # nil doesn't contain variables
    elif tree[0] == 'hd':
        return ('hd', substitute(tree[1], name, replacement))
    elif tree[0] == 'tl':
        return ('tl', substitute(tree[1], name, replacement))
    else:
        raise Exception('Unknown tree', tree)

def linearize(ast):
    if ast[0] == 'var':
        return ast[1]
    elif ast[0] == 'num':
        return str(ast[1])
    elif ast[0] == 'lam':
        return "(" + "\\" + ast[1] + "." + linearize(ast[2]) + ")"
    elif ast[0] == 'app':
        return "(" + linearize(ast[1]) + " " + linearize(ast[2]) + ")"
    elif ast[0] == 'neg':
        return "(-" + linearize(ast[1]) + ")"
    elif ast[0] == 'times':
        return "(" + linearize(ast[1]) + " * " + linearize(ast[2]) + ")"
    elif ast[0] == 'plus':
        return "(" + linearize(ast[1]) + " + " + linearize(ast[2]) + ")"
    elif ast[0] == 'minus':
        return "(" + linearize(ast[1]) + " - " + linearize(ast[2]) + ")"
    elif ast[0] == 'leq':
        return "(" + linearize(ast[1]) + " <= " + linearize(ast[2]) + ")"
    elif ast[0] == 'eq':
        return "(" + linearize(ast[1]) + " == " + linearize(ast[2]) + ")"
    elif ast[0] == 'if':
        return "(if " + linearize(ast[1]) + " then " + linearize(ast[2]) + " else " + linearize(ast[3]) + ")"
    elif ast[0] == 'let':
        return "(let " + ast[1] + " = " + linearize(ast[2]) + " in " + linearize(ast[3]) + ")"
    elif ast[0] == 'rec':
        return "(letrec " + ast[1] + " = " + linearize(ast[2]) + " in " + linearize(ast[3]) + ")"
    elif ast[0] == 'fix':
        return "(fix " + linearize(ast[1]) + ")"
    elif ast[0] == 'cons':
        return "(" + linearize(ast[1]) + " : " + linearize(ast[2]) + ")"
    elif ast[0] == 'nil':
        return "#"
    elif ast[0] == 'hd':
        return "(hd " + linearize(ast[1]) + ")"
    elif ast[0] == 'tl':
        return "(tl " + linearize(ast[1]) + ")"
    else:
        return ast

def main():
    import sys
    if len(sys.argv) != 2:
        #print("Usage: python interpreter.py <filename or expression>", file=sys.stderr)
        sys.exit(1)

    input_arg = sys.argv[1]

    if os.path.isfile(input_arg):
        # If the input is a valid file path, read from the file
        with open(input_arg, 'r') as file:
            expression = file.read()
    else:
        # Otherwise, treat the input as a direct expression
        expression = input_arg

    result = interpret(expression)
    print(f"\033[95m{result}\033[0m")

if __name__ == "__main__":
    main()
