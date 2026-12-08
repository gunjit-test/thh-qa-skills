# Mode: file - turn a reported bug/task into a ticket (was /lead-engine-ops QA side)

Goal: the tester already found something and wants it filed fast in the house format. Invoking
this mode with a specific bug IS the explicit order to file that one ticket.

## Inputs

The user's description, any screenshots/paths, ids, environment. Optionally "task" instead of bug.

## Steps

1. **Fill the slots** from reporting/ticket-format.md. Ask ONLY for slots that are missing and
   cannot be inferred (usually environment, or which account types were tried).
2. **Quick sanity check** (cheap, no runtime unless asked): does the claim match current code /
   current SHA? Is it obviously by design? If doubtful, say so in one line and ask whether to file
   anyway or run `claim` mode first.
3. **Affects line** - if the user tested only one account type, write `untested` for the others;
   never assume.
4. **Dedup** via the adapter. Match -> propose a comment instead.
5. **Attachments** - upload screenshots first, then file.
6. **File** one ticket via the adapter (reporting/adapters/<system>.md). Default owner from
   config.owners by area unless the user names someone.
7. Reply with the ticket number and title only.

Multiple bugs in one message -> draft all, show the list, file on confirmation, pacing per config.
