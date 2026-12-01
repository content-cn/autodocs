"""Demo (free): price the writer call from the opening failure, three ways.

Run: uv run python steps/try_bill.py
"""

from autodocs_project.llm import Usage, cost_usd

MODEL = "gemini-3.6-flash"
# 4,830 input tokens, none cached; 4,080 output tokens: 152 of text and 3,928 of thinking.
recorded = Usage(input_tokens=4830, output_tokens=152, thinking_tokens=3928)
cached = Usage(input_tokens=4830, output_tokens=152, thinking_tokens=3928, cached_tokens=4000)
no_thinking = Usage(input_tokens=4830, output_tokens=152)

print(f"as recorded:      ${cost_usd(MODEL, recorded):.5f}")
print(f"if 4,000 cached:  ${cost_usd(MODEL, cached):.5f}")
print(f"without thinking: ${cost_usd(MODEL, no_thinking):.5f}")
