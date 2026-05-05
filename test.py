import tkinter as tk
from tkinter import messagebox
from nltk import CFG
from nltk.parse import ChartParser




# Grammar

class GrammarProcessor:
    def __init__(self, grammar_text):
        self.grammar_text = grammar_text
        self.grammar = None

    def load_grammar(self):
        try:
            self.grammar = CFG.fromstring(self.grammar_text)
            return self.grammar
        except Exception as e:
            raise Exception(f"Grammar error:\n{e}")



# Derivation

class DerivationEngine:
    def __init__(self, parser):
        self.parser = parser

    def parse(self, sentence):
        return list(self.parser.parse(sentence))

    def get_left_derivation(self, tree):
        steps = []

        def traverse(t):
            if isinstance(t, str):
                return t
            children = [traverse(child) for child in t]
            step = f"{t.label()} -> {' '.join(children)}"
            steps.append(step)
            return ' '.join(children)

        traverse(tree)
        return steps

    def get_right_derivation(self, tree):
        steps = []

        def traverse(t):
            if isinstance(t, str):
                return t
            children = [traverse(child) for child in reversed(t)]
            step = f"{t.label()} -> {' '.join(children[::-1])}"
            steps.append(step)
            return ' '.join(children[::-1])

        traverse(tree)
        return steps



# AST

class TreeBuilder:
    def to_ast(self, tree):
        if isinstance(tree, str):
            return tree

        # Remove useless single-child nodes
        if len(tree) == 1:
            return self.to_ast(tree[0])

        return {
            "node": tree.label(),
            "children": [self.to_ast(child) for child in tree]
        }



# GUI App

class GUIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CFG Derivation & AST Generator")

        # Grammar input
        tk.Label(root, text="Grammar (BNF):").pack()
        self.grammar_input = tk.Text(root, height=10, width=60)
        self.grammar_input.pack()

        # Default grammar (so it works instantly)
        self.grammar_input.insert(tk.END, """S -> E
E -> E '+' T | E '-' T | T
T -> T '*' F | T '/' F | F
F -> '(' E ')' | VAR
VAR -> 'a' | 'b' | 'c'
""")

        # Sentence input
        tk.Label(root, text="Expression:").pack()
        self.sentence_input = tk.Entry(root, width=50)
        self.sentence_input.pack()
        self.sentence_input.insert(0, "a + b * c")

        # Derivation type
        self.derivation_type = tk.StringVar(value="left")
        tk.Radiobutton(root, text="Left Derivation", variable=self.derivation_type, value="left").pack()
        tk.Radiobutton(root, text="Right Derivation", variable=self.derivation_type, value="right").pack()

        # Run button
        tk.Button(root, text="Run", command=self.run).pack()

        # Output
        self.output = tk.Text(root, height=20, width=80)
        self.output.pack()

    def run(self):
        self.output.delete("1.0", tk.END)

        grammar_text = self.grammar_input.get("1.0", tk.END)
        sentence = self.sentence_input.get().split()

        try:
            # Process grammar
            gp = GrammarProcessor(grammar_text)
            grammar = gp.load_grammar()

            parser = ChartParser(grammar)
            engine = DerivationEngine(parser)

            trees = engine.parse(sentence)

            if not trees:
                self.output.insert(tk.END, "❌ No valid parse found.\n")
                return

            tree = trees[0]

            # Show derivation
            if self.derivation_type.get() == "left":
                derivation = engine.get_left_derivation(tree)
                self.output.insert(tk.END, "LEFT DERIVATION:\n")
            else:
                derivation = engine.get_right_derivation(tree)
                self.output.insert(tk.END, "RIGHT DERIVATION:\n")

            for step in derivation:
                self.output.insert(tk.END, step + "\n")

            # Show tree
            self.output.insert(tk.END, "\nDERIVATION TREE:\n")
            self.output.insert(tk.END, str(tree) + "\n")

            # Show AST
            tb = TreeBuilder()
            ast = tb.to_ast(tree)

            self.output.insert(tk.END, "\nABSTRACT SYNTAX TREE (AST):\n")
            self.output.insert(tk.END, str(ast) + "\n")

            # Visual tree popup (important for demo)
            tree.pretty_print()

        except Exception as e:
            messagebox.showerror("Error", str(e))


# ---------------------------
# MAIN
# ---------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = GUIApp(root)
    root.mainloop()