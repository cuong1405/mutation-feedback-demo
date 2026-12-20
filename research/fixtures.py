"""Contract pairs. All inputs and source expressions below are authored fixtures."""

from dataclasses import dataclass

# name, input, implementation expression, independently specified expected value
ROWS = {
    "case": [
        ("currency", "eur", "x.upper()", "EUR"),
        ("extension", "notes.pdf", 'x.split(".")[-1].upper()', "PDF"),
        (
            "initials",
            "new york city",
            '"".join(w[0] for w in x.split()).upper()',
            "NYC",
        ),
        ("country", "us-west", "x[:2].upper()", "US"),
        ("status", 201, '"OK" if x < 400 else "FAIL"', "OK"),
    ],
    "order": [
        ("positives", [3, -2, 1, 4], "[i for i in x if i > 0]", [3, 1, 4]),
        ("factors", 6, "[i for i in range(1,x+1) if x%i == 0]", [1, 2, 3, 6]),
        ("words", "red green blue", "x.split()", ["red", "green", "blue"]),
        ("squares", 3, "[i*i for i in range(1,x+1)]", [1, 4, 9]),
        ("odd_digits", "12357", "[int(i) for i in x if int(i)%2]", [1, 3, 5, 7]),
    ],
    "space": [
        ("greeting", "Ada", '"Hello " + x', "Hello Ada"),
        ("receipt", 7, 'f"Total {x}"', "Total 7"),
        ("address", ["12", "Main"], '" ".join(x)', "12 Main"),
        ("filename", "app.py", 'x.split(".")[0]', "app"),
        ("label", 42, 'f"ID-{x}"', "ID-42"),
    ],
    "precision": [
        ("half", 7, "x / 2", 3.5),
        ("percent", 25, "x / 100", 0.25),
        ("area", 1.5, "x*x", 2.25),
        ("mean", [2, 3], "sum(x)/len(x)", 2.5),
        ("tax", 60, "x * 0.125", 7.5),
    ],
}
EDIT = {
    "case": "y.lower()",
    "order": "y[::-1]",
    "space": '" " + y',
    "precision": "y + 0.005",
}


@dataclass
class Task:
    kind: str
    name: str
    x: object
    expr: str
    target: object

    def values(self):
        x = self.x
        y = eval(self.expr, {}, {"x": x})
        assert y == self.target
        seen = eval(EDIT[self.kind], {}, {"y": y})
        if self.kind == "order":
            valid = [y[1:] + y[:1], [y[1], y[0]] + y[2:]]
            bad = [y[:-1], y + [y[0]]]
        elif self.kind == "case":
            valid = [y.capitalize(), y[0].lower() + y[1:]]
            bad = [y[:-1], y + "X"]
        elif self.kind == "space":
            valid = [y + " ", "\t" + y + "\n"]
            bad = [y[:-1], y + "X"]
        else:
            valid = [y - 0.004, y + 0.009]
            bad = [y - 0.02, y + 1]
        vals = [y, seen, *valid, *bad]
        assert len(set(map(repr, vals))) == 6
        return vals


TASKS = [Task(kind, *row) for kind, rows in ROWS.items() for row in rows]
