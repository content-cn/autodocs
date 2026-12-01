# Stop condition

Written before the loop was coded, and kept next to it in
`src/autodocs_project/agent.py`:

> Stop when the model replies with no tool call and its text passes the done
check (**done**), or after `max_steps` (**cap**). Nothing else ends the run.

(Before tools, the rule was worded "an ANSWER passes the done check". Now the
model answers with plain text and asks for work by calling tools, so a reply
with a tool call is never done: its results go back and the loop goes round
again.)

Two rules learned from the loop without tools:

1. **The cap is not optional.** Without it, a goal the agent can't
meet keeps spending. Every call re-sends the whole message list, so
each step costs more than the last. With tools it is easier to
hit: a model that keeps asking for tools never replies, and only the cap
stops it.
2. **A done check needs an honest exit.** If the only way to be
"done" is to produce something the agent can't truly know (a ticket
number that doesn't exist), it may invent one that passes the check.
Let it say the information isn't there: `honest_ticket_check`
accepts "No ticket is referenced", and rejects tickets that aren't
in the source.

One rule learned from the loop with tools:

3. **A tool call is not an answer.** Every call the model asks for gets its
result, all in one message. A lost result raises no error: the model asks
again, and the run costs an extra step.
