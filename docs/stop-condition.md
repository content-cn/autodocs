# Stop condition

Written before the loop was coded, and kept next to it in
`src/autodocs_project/agent.py`:

> Stop when the model replies with no tool call and its answer fits the output
> contract (**done**), or when a ceiling is reached: the step cap, the token
> budget or the time limit. A model call that fails for good also ends the run.
> After four rounds in a row in which every tool call failed, give up.

Rules learned so far:

1. **The cap is not optional.**
2. **A done check needs an honest exit.**
3. **A tool call is not an answer.** Every call gets its result.
4. **A shape is not the truth.** Check the content against the code.
5. **Advice is not a limit.** The budget line asks; only the check stops.
6. **An engine brings its own limits.** The LangChain engine applies only the
   step cap. Token budget, time limit, give-up and the failure switch belong to
   the hand loop.
7. **Half an answer is no answer.** If the answer is cut off at the output
   cap, the run ends with "output cap reached". Thinking counts toward the cap.
