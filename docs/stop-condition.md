# Stop condition
Written before the loop was coded, and kept next to it in
`src/autodocs_project/agent.py`:
> Stop when the model replies with no tool call and its text passes the done
check (**done**), or after `max_steps` (**cap**). Nothing else ends the run.
Rules learned so far:
1. **The cap is not optional.** A model that keeps asking for tools never
replies, and only the cap stops it.
2. **A done check needs an honest exit.** Let the agent say the information
isn't there.
3. **A tool call is not an answer.** Every call the model asks for gets its
result, all in one message.
