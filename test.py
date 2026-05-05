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
                return
            rhs = []
            for child in t:
                rhs.append(f"'{child}'" if isinstance(child, str) else child.label())
            steps.append(f"{t.label()} -> {' '.join(rhs)}")
            for child in t:
                traverse(child)

        traverse(tree)
        return steps

    def get_right_derivation(self, tree):
        steps = []

        def traverse(t):
            if isinstance(t, str):
                return
            rhs = []
            for child in t:
                rhs.append(f"'{child}'" if isinstance(child, str) else child.label())
            steps.append(f"{t.label()} -> {' '.join(rhs)}")
            for child in reversed(list(t)):
                traverse(child)

        traverse(tree)
        return steps



# AST

class TreeBuilder:
    OPERATORS = {'+', '-', '*', '/'}
    PARENS = {'(', ')'}

    def to_ast(self, tree):
        if isinstance(tree, str):
            return tree

        # Collapse single-child nodes (E->T->F->VAR chains)
        if len(tree) == 1:
            return self.to_ast(tree[0])

        # Find operator terminals and non-trivial operands (strip parens)
        ops = [c for c in tree if isinstance(c, str) and c in self.OPERATORS]
        operands = [c for c in tree if not (isinstance(c, str) and c in self.OPERATORS | self.PARENS)]

        if len(ops) == 1:
            return {
                "node": ops[0],
                "children": [self.to_ast(op) for op in operands]
            }

        # Parenthesised group: strip parens and recurse on the inner content
        inner = [c for c in tree if not (isinstance(c, str) and c in self.PARENS)]
        if len(inner) == 1:
            return self.to_ast(inner[0])

        # Fallback (should not be reached with a standard arithmetic grammar)
        return {
            "node": tree.label(),
            "children": [self.to_ast(c) for c in inner]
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
        all_vars_str = "'a' | 'b' | 'c' | 'd' | 'e' | 'f' | 'g' | 'h' | 'i' | 'j' | 'k' | 'l' | 'm' | 'n' | 'o' | 'p' | 'q' | 'r' | 's' | 't' | 'u' | 'v' | 'w' | 'x' | 'y' | 'z' | '1' | '2' | '3' | '4' | '5' | '6' | '7' | '8' | '9' | '0'"

        self.grammar_input.insert(tk.END, f"""
E -> E '+' T | E '-' T | T
T -> T '*' F | T '/' F | F
F -> '(' E ')' | {all_vars_str}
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
        # Show graph button (opens separate window)
        tk.Button(root, text="Show Graph", command=self.show_graph).pack()

        # last parsed tree/ast for graphical view
        self.last_tree = None
        self.last_ast = None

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
            # store parsed tree and ast for graphical viewing (not shown as raw text)
            self.last_tree = tree
            tb = TreeBuilder()
            self.last_ast = tb.to_ast(tree)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_graph(self):
        if not self.last_tree or not self.last_ast:
            messagebox.showinfo("No graph", "Run parsing first to generate graphs.")
            return

        win = tk.Toplevel(self.root)
        win.title("Derivation Tree & AST")

        left = tk.Canvas(win, width=500, height=500, bg="white")
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        right = tk.Canvas(win, width=500, height=500, bg="white")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        def build_nltk_data(t, x_counter=None, depth=0):
            """Returns (positions, nodes_map, root_id) with consistent tuple keys."""
            if x_counter is None:
                x_counter = [0]
            positions = {}
            nodes_map = {}

            def walk(node, d):
                if isinstance(node, str):
                    nid = ('L', x_counter[0])
                    x_counter[0] += 1
                    positions[nid] = (x_counter[0] - 1, d)
                    nodes_map[nid] = {'label': node, 'children_ids': []}
                    return nid
                child_ids = []
                for child in node:
                    child_ids.append(walk(child, d + 1))
                xs = [positions[cid][0] for cid in child_ids]
                x = sum(xs) / len(xs) if xs else x_counter[0]
                nid = ('N', id(node))
                positions[nid] = (x, d)
                nodes_map[nid] = {'label': node.label(), 'children_ids': child_ids}
                return nid

            walk(t, depth)
            return positions, nodes_map

        def build_ast_data(n, x_counter=None, depth=0):
            """Returns (positions, nodes_map, root_id) for AST dict."""
            if x_counter is None:
                x_counter = [0]
            positions = {}
            nodes_map = {}

            def walk(node, d):
                if isinstance(node, str):
                    nid = ('L', x_counter[0])
                    x_counter[0] += 1
                    positions[nid] = (x_counter[0] - 1, d)
                    nodes_map[nid] = {'label': node, 'children_ids': []}
                    return nid
                child_ids = []
                for child in node.get('children', []):
                    child_ids.append(walk(child, d + 1))
                xs = [positions[cid][0] for cid in child_ids]
                x = sum(xs) / len(xs) if xs else x_counter[0]
                nid = ('N', id(node))
                positions[nid] = (x, d)
                nodes_map[nid] = {'label': node.get('node', ''), 'children_ids': child_ids}
                return nid

            walk(n, depth)
            return positions, nodes_map

        def draw_on_canvas(canvas, positions, nodes_map, x_scale=80, y_scale=80):
            for pid, node_data in nodes_map.items():
                if pid not in positions:
                    continue
                px, py = positions[pid]
                for cid in node_data.get('children_ids', []):
                    if cid in positions:
                        cx, cy = positions[cid]
                        canvas.create_line(
                            px * x_scale + 50, py * y_scale + 30,
                            cx * x_scale + 50, cy * y_scale + 30
                        )
            for pid, (x, y) in positions.items():
                label = nodes_map.get(pid, {}).get('label', '')
                cx = x * x_scale + 50
                cy = y * y_scale + 30
                r = 20
                canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#e0f7fa", outline="#00796b")
                canvas.create_text(cx, cy, text=str(label), font=("Arial", 10))

        nltk_positions, nltk_map = build_nltk_data(self.last_tree)
        ast_positions, ast_map = build_ast_data(self.last_ast)

        draw_on_canvas(left, nltk_positions, nltk_map)
        draw_on_canvas(right, ast_positions, ast_map)


# ---------------------------
# MAIN
# ---------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = GUIApp(root)
    root.mainloop()