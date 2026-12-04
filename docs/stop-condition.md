# Stop condition
Written before the loop was coded, and kept next to it in
`src/autodocs_project/agent.py`:
> Stop when the model replies with no tool call and its answer **fits the
output contract** (**done**), or after `max_steps` (**cap**). Nothing else
ends the run.
Rules learned so far:
1. **The cap is not optional.**
2. **A done check needs an honest exit.**
3. **A tool call is not an answer.** Every call gets its result.
4. **A shape is not the truth.** An answer that fits the contract is only
checked for its shape. Check its content against the code.
