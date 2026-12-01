# Stop condition

Written before the loop was coded, and kept next to it in
`src/autodocs_project/agent.py` (`run_agent`):

> Stop when the model replies with no tool call and its answer **fits the
output contract** (**done**), or after `max_steps` (**cap**). Nothing else
ends the run.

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

One rule learned from the output contract:

4. **A shape is not the truth.** An answer that does not fit the contract is
not a result: the run ends with no write-up, and the stop reason says
`answer did not match the schema` (retrying a bad answer is a design
decision, left to Session 4). An answer that does fit is still only checked
for its shape. Content is checked against the code: the functions in the write-up
against the functions found in the code (`changed`), the docstring map
(`docstrings`) in the run record, and invented claims by a person reading
the write-up.

Rules learned from failures (Session 4):

5. **Every run has hard limits, and each has its own stop reason.** The step
cap, a token budget (written into every turn as advice, and enforced as a
stop), a wall-clock limit (checked between steps, so it never cuts a call
short), and a give-up after 4 rounds in which every tool call failed (a nudge
at 2). Advice in a prompt is not a limit.
6. **A failure inside the run is data; a failure of the model call ends it
honestly.** A tool failure goes back to the model as `{"error": …}` and the run
continues. A model error (after the SDK's retries for temporary errors) ends the
run with `model error: <type>`, and the run record is still written with the work
done so far.
7. **Impossible runs never start.** Everything that can be checked for free
(key, priced model, limits, repository, branches, a non-empty diff) is checked
before the first model call: `Not started: …`, exit code 2.

## Session 6 addition: the output cap

A model reply that stops because it reached `max_output_tokens` (`cut_off`) ends the run at once with
"output cap reached (thinking counts toward it)". Thinking tokens count toward that cap, so a short
visible answer can still hit it. The token budget now counts input, output and thinking tokens.
