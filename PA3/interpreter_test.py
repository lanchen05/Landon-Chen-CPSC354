from interpreter import interpret, substitute, evaluate, LambdaCalculusTransformer, parser, linearize
from lark import Lark, Transformer
from colorama import Fore, Style

# for testing the grammar, the parser and the conversion to ASTs
def print_trees(source_code):
    print("Source code:", source_code); print()
    cst = parser.parse(source_code)
    #print("CST:", cst); print()
    ast = LambdaCalculusTransformer().transform(cst)
    print("AST:", ast); print()
    print("===\n")

# convert concrete syntax to AST
def ast(source_code):
    result = LambdaCalculusTransformer().transform(parser.parse(source_code))
    # Unwrap single expressions from prog tuple for backwards compatibility
    if result[0] == 'prog' and len(result) == 2:
        return result[1]
    return result

def print_ast(source_code):
    print()
    print("AST:", ast(source_code))
    print()

def test_parse():
    MAGENTA = '\033[95m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    
    assert ast(r"x") == ('var', 'x')
    print(f"AST {MAGENTA}x{RESET} == ('var', 'x')")
    
    assert ast(r"(((x)) ((y)))") == ('app', ('var', 'x'), ('var', 'y'))
    print(f"AST {MAGENTA}(((x)) ((y))){RESET} == ('app', ('var', 'x'), ('var', 'y'))")
    
    assert ast(r"x y") == ('app', ('var', 'x'), ('var', 'y'))
    print(f"AST {MAGENTA}x y{RESET} == ('app', ('var', 'x'), ('var', 'y'))")
    
    assert ast(r"x y z") == ('app', ('app', ('var', 'x'), ('var', 'y')), ('var', 'z'))
    print(f"AST {MAGENTA}x y z{RESET} == ('app', ('app', ('var', 'x'), ('var', 'y')), ('var', 'z'))")
    
    assert ast(r"\x.y") == ('lam', 'x', ('var', 'y'))
    print(f"AST {MAGENTA}\\x.y{RESET} == ('lam', 'x', ('var', 'y'))")
    
    assert ast(r"\x.x y") == ('lam', 'x', ('app', ('var', 'x'), ('var', 'y')))
    print(f"AST {MAGENTA}\\x.x y{RESET} == ('lam', 'x', ('app', ('var', 'x'), ('var', 'y')))")
    
    assert ast(r"\x.x y z") == ('lam', 'x', ('app', ('app', ('var', 'x'), ('var', 'y')), ('var', 'z')))
    print(f"AST {MAGENTA}\\x.x y z{RESET} == ('lam', 'x', ('app', ('app', ('var', 'x'), ('var', 'y')), ('var', 'z')))")
    
    assert ast(r"\x. \y. \z. x y z") == ('lam', 'x', ('lam', 'y', ('lam', 'z', ('app', ('app', ('var', 'x'), ('var', 'y')), ('var', 'z')))))
    print(f"AST {MAGENTA}\\x. \\y. \\z. x y z{RESET} == ('lam', 'x', ('lam', 'y', ('lam', 'z', ('app', ('app', ('var', 'x'), ('var', 'y')), ('var', 'z')))))")
    
    assert ast(r"\x. x a") == ('lam', 'x', ('app', ('var', 'x'), ('var', 'a')))
    print(f"AST {MAGENTA}\\x. x a{RESET} == ('lam', 'x', ('app', ('var', 'x'), ('var', 'a')))")
    
    assert ast(r"\x. x (\y. y)") == ('lam', 'x', ('app', ('var', 'x'), ('lam', 'y', ('var', 'y'))))
    print(f"AST {MAGENTA}\\x. x (\\y. y){RESET} == ('lam', 'x', ('app', ('var', 'x'), ('lam', 'y', ('var', 'y'))))")
    
    assert ast(r"\x. x (\y. y (\z. z z2))") == ('lam', 'x', ('app', ('var', 'x'), ('lam', 'y', ('app', ('var', 'y'), ('lam', 'z', ('app', ('var', 'z'), ('var', 'z2')))))))
    print(f"AST {MAGENTA}\\x. x (\\y. y (\\z. z z2)){RESET} == ('lam', 'x', ('app', ('var', 'x'), ('lam', 'y', ('app', ('var', 'y'), ('lam', 'z', ('app', ('var', 'z'), ('var', 'z2')))))))")
    
    assert ast(r"\x. y z (\a. b (\c. d e f))") == ('lam', 'x', ('app', ('app', ('var', 'y'), ('var', 'z')), ('lam', 'a', ('app', ('var', 'b'), ('lam', 'c', ('app', ('app', ('var', 'd'), ('var', 'e')), ('var', 'f')))))))
    print(f"AST {MAGENTA}\\x. y z (\\a. b (\\c. d e f)){RESET} == ('lam', 'x', ('app', ('app', ('var', 'y'), ('var', 'z')), ('lam', 'a', ('app', ('var', 'b'), ('lam', 'c', ('app', ('app', ('var', 'd'), ('var', 'e')), ('var', 'f')))))))")
    
    # New grammar tests
    assert ast(r"42") == ('num', 42.0)
    print(f"AST {BLUE}42{RESET} == ('num', 42.0)")
    
    assert ast(r"2 + 3") == ('plus', ('num', 2.0), ('num', 3.0))
    print(f"AST {BLUE}2 + 3{RESET} == ('plus', ('num', 2.0), ('num', 3.0))")
    
    assert ast(r"2 * 3") == ('times', ('num', 2.0), ('num', 3.0))
    print(f"AST {BLUE}2 * 3{RESET} == ('times', ('num', 2.0), ('num', 3.0))")
    
    assert ast(r"2 + 3 * 4") == ('plus', ('num', 2.0), ('times', ('num', 3.0), ('num', 4.0)))
    print(f"AST {BLUE}2 + 3 * 4{RESET} == ('plus', ('num', 2.0), ('times', ('num', 3.0), ('num', 4.0)))")
    
    assert ast(r"-5") == ('neg', ('num', 5.0))
    print(f"AST {BLUE}-5{RESET} == ('neg', ('num', 5.0))")
    
    assert ast(r"3 <= 5") == ('leq', ('num', 3.0), ('num', 5.0))
    print(f"AST {BLUE}3 <= 5{RESET} == ('leq', ('num', 3.0), ('num', 5.0))")
    
    assert ast(r"3 == 5") == ('eq', ('num', 3.0), ('num', 5.0))
    print(f"AST {BLUE}3 == 5{RESET} == ('eq', ('num', 3.0), ('num', 5.0))")
    
    assert ast(r"if x then y else z") == ('if', ('var', 'x'), ('var', 'y'), ('var', 'z'))
    print(f"AST {BLUE}if x then y else z{RESET} == ('if', ('var', 'x'), ('var', 'y'), ('var', 'z'))")
    
    assert ast(r"let x = 5 in x") == ('let', 'x', ('num', 5.0), ('var', 'x'))
    print(f"AST {BLUE}let x = 5 in x{RESET} == ('let', 'x', ('num', 5.0), ('var', 'x'))")
    
    assert ast(r"letrec f = x in f") == ('rec', 'f', ('var', 'x'), ('var', 'f'))
    print(f"AST {BLUE}letrec f = x in f{RESET} == ('rec', 'f', ('var', 'x'), ('var', 'f'))")
    
    assert ast(r"#") == ('nil',)
    print(f"AST {BLUE}#{RESET} == ('nil',)")
    
    assert ast(r"1 : 2 : #") == ('cons', ('num', 1.0), ('cons', ('num', 2.0), ('nil',)))
    print(f"AST {BLUE}1 : 2 : #{RESET} == ('cons', ('num', 1.0), ('cons', ('num', 2.0), ('nil',)))")
    
    assert ast(r"hd x") == ('hd', ('var', 'x'))
    print(f"AST {BLUE}hd x{RESET} == ('hd', ('var', 'x'))")
    
    assert ast(r"tl x") == ('tl', ('var', 'x'))
    print(f"AST {BLUE}tl x{RESET} == ('tl', ('var', 'x'))")
    
    print("\nParser: All tests passed!\n")

def test_substitute():
    MAGENTA = '\033[95m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    
    # x [y/x] = y
    assert substitute(('var', 'x'), 'x', ('var', 'y')) == ('var', 'y')
    print(f"SUBST {MAGENTA}x [y/x]{RESET} == ('var', 'y')")
    
    # \x.x [y/x] = (\x.x)
    assert substitute(('lam', 'x', ('var', 'x')), 'x', ('var', 'y')) == ('lam', 'x', ('var', 'x'))
    print(f"SUBST {MAGENTA}\\x.x [y/x]{RESET} == ('lam', 'x', ('var', 'x'))")
    
    # (x x) [y/x] = y y
    assert substitute(('app', ('var', 'x'), ('var', 'x')), 'x', ('var', 'y')) == ('app', ('var', 'y'), ('var', 'y'))
    print(f"SUBST {MAGENTA}(x x) [y/x]{RESET} == ('app', ('var', 'y'), ('var', 'y'))")
    
    # (\y. x ) [y/x] = (\Var1. y)
    assert substitute(('lam', 'y', ('var', 'x')), 'x', ('var', 'y')) == ('lam', 'Var1', ('var', 'y'))
    print(f"SUBST {MAGENTA}\\y. x [y/x]{RESET} == ('lam', 'Var1', ('var', 'y'))")
    
    # New grammar tests
    # (x + 1) [2/x] = (2 + 1)
    assert substitute(('plus', ('var', 'x'), ('num', 1.0)), 'x', ('num', 2.0)) == ('plus', ('num', 2.0), ('num', 1.0))
    print(f"SUBST {BLUE}(x + 1) [2/x]{RESET} == ('plus', ('num', 2.0), ('num', 1.0))")
    
    # (x : xs) [y/x] = (y : xs)
    assert substitute(('cons', ('var', 'x'), ('var', 'xs')), 'x', ('var', 'y')) == ('cons', ('var', 'y'), ('var', 'xs'))
    print(f"SUBST {BLUE}(x : xs) [y/x]{RESET} == ('cons', ('var', 'y'), ('var', 'xs'))")
    
    # (hd x) [y/x] = (hd y)
    assert substitute(('hd', ('var', 'x')), 'x', ('var', 'y')) == ('hd', ('var', 'y'))
    print(f"SUBST {BLUE}(hd x) [y/x]{RESET} == ('hd', ('var', 'y'))")
    
    # (if x then a else b) [y/x] = (if y then a else b)
    assert substitute(('if', ('var', 'x'), ('var', 'a'), ('var', 'b')), 'x', ('var', 'y')) == ('if', ('var', 'y'), ('var', 'a'), ('var', 'b'))
    print(f"SUBST {BLUE}(if x then a else b) [y/x]{RESET} == ('if', ('var', 'y'), ('var', 'a'), ('var', 'b'))")
    
    # (let x = 5 in x) [y/x] = (let x = 5 in x)  -- x is bound
    result = substitute(('let', 'x', ('num', 5.0), ('var', 'x')), 'x', ('var', 'y'))
    assert result[0] == 'let' and result[2] == ('num', 5.0) and result[3] == ('var', result[1])
    print(f"SUBST {BLUE}(let x = 5 in x) [y/x]{RESET} == binding shadowed")

    print("\nsubstitute(): All tests passed!\n")

def test_evaluate():
    MAGENTA = '\033[95m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    
    # EVAL x == x
    assert linearize(evaluate(ast(r"x"))) == "x"
    print(f"EVAL {MAGENTA}x{RESET} == x")
    
    # EVAL x y == (x y)
    assert linearize(evaluate(ast(r"x y"))) == "(x y)"
    print(f"EVAL {MAGENTA}x y{RESET} == (x y)")
    
    # EVAL x y z == ((x y) z)
    assert linearize(evaluate(ast(r"x y z"))) == "((x y) z)"
    print(f"EVAL {MAGENTA}x y z{RESET} == ((x y) z)")
    
    # EVAL x (y z) == (x (y z))
    assert linearize(evaluate(ast(r"x (y z)"))) == "(x (y z))"
    print(f"EVAL {MAGENTA}x (y z){RESET} == (x (y z))")
    
    # EVAL \x.y == \x.y
    assert linearize(evaluate(ast(r"\x.y"))) == r"(\x.y)"
    print(f"EVAL {MAGENTA}\\x.y{RESET} == \\x.y")
    
    # EVAL (\x.x) y == y
    assert linearize(evaluate(ast(r"(\x.x) y"))) == "y"
    print(f"EVAL {MAGENTA}(\\x.x) y{RESET} == y")
    
    # New grammar tests
    # EVAL 2 + 3 * 4 == 14.0
    assert linearize(evaluate(ast(r"2 + 3 * 4"))) == "14.0"
    print(f"EVAL {BLUE}2 + 3 * 4{RESET} == 14.0")
    
    # EVAL -5 * 3 == -15.0
    assert linearize(evaluate(ast(r"-5 * 3"))) == "-15.0"
    print(f"EVAL {BLUE}-5 * 3{RESET} == -15.0")
    
    # EVAL 3 <= 5 == 1.0
    assert linearize(evaluate(ast(r"3 <= 5"))) == "1.0"
    print(f"EVAL {BLUE}3 <= 5{RESET} == 1.0")
    
    # EVAL 7 <= 5 == 0.0
    assert linearize(evaluate(ast(r"7 <= 5"))) == "0.0"
    print(f"EVAL {BLUE}7 <= 5{RESET} == 0.0")
    
    # EVAL (1:2:#) == (1:#) == 0.0
    assert linearize(evaluate(ast(r"(1 : 2 : #) == (1 : #)"))) == "0.0"
    print(f"EVAL {BLUE}(1 : 2 : #) == (1 : #){RESET} == 0.0")
    
    # EVAL if 1 then 10 else 20 == 10.0
    assert linearize(evaluate(ast(r"if 1 then 10 else 20"))) == "10.0"
    print(f"EVAL {BLUE}if 1 then 10 else 20{RESET} == 10.0")
    
    # EVAL if 0 then 10 else 20 == 20.0
    assert linearize(evaluate(ast(r"if 0 then 10 else 20"))) == "20.0"
    print(f"EVAL {BLUE}if 0 then 10 else 20{RESET} == 20.0")
    
    # EVAL let x = 5 in x + 10 == 15.0
    assert linearize(evaluate(ast(r"let x = 5 in x + 10"))) == "15.0"
    print(f"EVAL {BLUE}let x = 5 in x + 10{RESET} == 15.0")
    
    # EVAL hd (1 : 2 : #) == 1.0
    assert linearize(evaluate(ast(r"hd (1 : 2 : #)"))) == "1.0"
    print(f"EVAL {BLUE}hd (1 : 2 : #){RESET} == 1.0")
    
    # EVAL tl (1 : 2 : #) == (2 : #)
    assert linearize(evaluate(ast(r"tl (1 : 2 : #)"))) == "(2.0 : #)"
    print(f"EVAL {BLUE}tl (1 : 2 : #){RESET} == (2.0 : #)")
    
    # EVAL (\x. x + 1) 5 == 6.0
    assert linearize(evaluate(ast(r"(\x. x + 1) 5"))) == "6.0"
    print(f"EVAL {BLUE}(\\x. x + 1) 5{RESET} == 6.0")
    
    # EVAL letrec fact = \n. if n <= 1 then 1 else n * fact (n - 1) in fact 5 == 120.0
    assert linearize(evaluate(ast(r"letrec fact = \n. if n <= 1 then 1 else n * fact (n - 1) in fact 5"))) == "120.0"
    print(f"EVAL {BLUE}letrec fact = \\n. if n <= 1 then 1 else n * fact (n - 1) in fact 5{RESET} == 120.0")

    print("\nevaluate(): All tests passed!\n")

def test_interpret():
    MAGENTA = '\033[95m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    
    print(f"Testing {MAGENTA}x{RESET} --> {interpret('x')}")
    print(f"Testing {MAGENTA}x y{RESET} --> {interpret('x y')}")
    input=r"\x.x"; output = interpret(input); print(f"Testing {MAGENTA}{input}{RESET} --> {output}")
    input=r"(\x.x) y"; output = interpret(input); print(f"Testing {MAGENTA}{input}{RESET} --> {output}")
    input=r"(\x.\y.x y) y"; output = interpret(input); print(f"Testing {MAGENTA}{input}{RESET} --> {output}")
    
    # New grammar tests
    input=r"2 + 3 * 4"; output = interpret(input); print(f"Testing {BLUE}{input}{RESET} --> {output}")
    input=r"let x = 5 in x + 10"; output = interpret(input); print(f"Testing {BLUE}{input}{RESET} --> {output}")
    input=r"if 3 <= 5 then 100 else 200"; output = interpret(input); print(f"Testing {BLUE}{input}{RESET} --> {output}")
    input=r"hd (1 : 2 : 3 : #)"; output = interpret(input); print(f"Testing {BLUE}{input}{RESET} --> {output}")
    input=r"letrec sum = \n. if n <= 0 then 0 else n + sum (n - 1) in sum 5"; output = interpret(input); print(f"Testing {BLUE}{input}{RESET} --> {output}")
    input=r"1 + 1 ;; 2 * 3 ;; 4 - 1"; output = interpret(input); print(f"Testing {BLUE}{input}{RESET} --> {output}")

    print("\ninterpret(): All tests passed!\n")

if __name__ == "__main__":
    print(Fore.GREEN + "\nTEST PARSING\n" + Style.RESET_ALL); test_parse()
    print(Fore.GREEN + "\nTEST SUBSTITUTION\n" + Style.RESET_ALL); test_substitute()
    print(Fore.GREEN + "\nTEST EVALUATION\n" + Style.RESET_ALL); test_evaluate()
    print(Fore.GREEN + "\nTEST INTERPRETATION\n" + Style.RESET_ALL); test_interpret()
