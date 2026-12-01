"""Demo: the model says a function in a broken file is 'implemented'; code corrects it."""

from writeup_1_facts import FunctionNote, Writeup, correct_against_facts

writeup = Writeup(
    title="refactor(reports): split the reports module", summary="Splits reports.",
    changes=["reports split into three files"],
    functions=[FunctionNote(path="shoplite/services/reports/stock.py", function="low_stock",
                            body="implemented", what_it_does="Lists products low on stock.",
                            docstring_updated=False)],
    release_note="", could_not_determine=[])
for line in correct_against_facts(writeup, ["shoplite/services/reports/stock.py"]):
    print(line)
print(writeup.functions[0].body)
