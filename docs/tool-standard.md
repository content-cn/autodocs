# The tool standard
Every AutoDocs tool meets these rules before it is offered to the model.

1. **One typed function.** Every argument has a type hint; the schema the model
sees is generated from them (`Tool.from_function`), never written by hand.
2. **The docstring is the description.** It says what the tool returns and the
meaning of every argument (for example "line_number starts at 1"). A wrong
description is not caught by any check (`steps/wrong_description.py`).
3. **Strict arguments.** `StrictArgs`: no extra fields, no silent type
conversion. Invalid arguments are never run; the error goes back to the model.
4. **Stay inside the workspace.** A path argument is resolved and refused if it
points outside the folder the tool may read (`safe_path`).
5. **Every call gets its result, all in one message, with its call's id.**
Dropping one result raises no error; the model asks again
(`steps/lost_result.py`).
6. **Name the failure honestly.** The practice tools return `-1` or an empty
value when a file is missing. That is acceptable for throwaway tools only.

The three repository tools (`read_diff`, `open_file`, `write_docstring`) are
checked against this list.
