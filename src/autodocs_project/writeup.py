"""The output contract: the fields AutoDocs must return, checked by pydantic."""

from typing import Literal  # NEW

from pydantic import BaseModel, Field, ValidationError


# One changed function, as the model must describe it.
class FunctionNote(BaseModel):
    """What one changed function does, as read from its code."""

    path: str = Field(description="File path from the repo root.")
    function: str = Field(description="Function name, or Class.method.")
    # NEW: a required status for every function.
    body: Literal["implemented", "empty", "not read"] = Field(
        description=(
            "'empty' if the body is only ..., pass or a TODO; 'not read' if you did not "
            "open it. Describe behaviour only when 'implemented'."
        )
    )
    what_it_does: str = Field(description="One sentence, only from code you read.")
    docstring_updated: bool = Field(
        description="True if you called write_docstring for it."
    )


# The whole answer. could_not_determine is the honest exit.
class Writeup(BaseModel):
    """The pull request write-up for one branch."""

    title: str = Field(
        description="PR title in conventional-commit form, e.g. 'feat(x): ...'."
    )
    summary: str = Field(description="Two to four sentences for a reviewer.")
    changes: list[str] = Field(description="One bullet per behaviour change.")
    functions: list[FunctionNote] = Field(
        description="Every application function (not tests or migrations) the branch changes."
    )
    release_note: str = Field(
        description="One Keep a Changelog line for users; '' if none."
    )
    could_not_determine: list[str] = Field(
        description=(
            "Required. What you could not establish from code you read: empty bodies, "
            "files that do not parse, helpers you did not open. [] only if nothing."
        )
    )


if __name__ == "__main__":
    answer = {
        "title": "feat(coupons): stack a percent-off and a flat coupon",
        "summary": "An order can now use two coupons.",
        "changes": ["apply_coupon accepts two coupons"],
        "functions": [],
        "release_note": "Added: stack two coupons on one order.",
        "could_not_determine": [],
    }
    print(Writeup.model_validate(answer).title)

    del answer["release_note"]  # the same answer, one field short
    try:
        Writeup.model_validate(answer)
    except ValidationError as exc:
        print(exc.errors()[0]["loc"], exc.errors()[0]["msg"])
