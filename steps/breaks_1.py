"""Step 11: break it on purpose: an empty function the contract lets through."""

# On feat/review-moderation, score_review_text has the body `...` and its
# docstring was deleted. The first runs below are recorded answers from
# the step-2 contract (no body field); no model is called here.

from writeup_1 import FunctionNote, Writeup

RECORDED = [
    "Placeholder function for scoring review text using a moderation model.",
    "Stub function for scoring review text with a moderation model.",
]

for run, sentence in enumerate(RECORDED, start=1):
    writeup = Writeup(
        title="feat(reviews): flag and hide reviews",
        summary="Reviews can be flagged and hidden.",
        changes=["a flag endpoint", "a hidden-reviews list"],
        functions=[
            FunctionNote(
                path="shoplite/services/reviews.py",
                function="score_review_text",
                what_it_does=sentence,
                docstring_updated=False,
            )
        ],
        release_note="Customers can flag reviews.",
        could_not_determine=[],  # the model did not list it
    )
    note = writeup.functions[0]
    # The answer fits the contract. Can code tell the function is empty?
    print(f"run {run}: contract accepted it")
    print(f"  what_it_does: {note.what_it_does}")
    print(f"  could_not_determine: {writeup.could_not_determine}")
    print(f"  is there a field to check? {hasattr(note, 'body')}")
