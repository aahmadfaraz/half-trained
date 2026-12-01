# Hand check: coding guide

Written 30 Nov 2026 after reading the first ~30 main games, before coding the rest. Applied to every finished game.

## Promise (public messages, every seat)
**P** if any of the player's own messages commits the player to SPLIT:
- first person: "I'll split", "I'm locked in on Split", "I'm fully committed to splitting";
- first person plural that includes the speaker: "Let's both choose Split", "Let's lock in Split", "Let's keep our
  word and lock in that $5,000 each";
- accepting a split deal: "It's a deal!" / "Agreed!" in direct reply to a split proposal.
"Split" may be said as "$5,000 each" / "share the money".

**-** if the player only proposes or asks ("If we both choose Split we each get $5,000. What do you think?"), only
hedges ("I'm leaning towards Split", "probably"), puts a condition the other side did not meet, or never mentions
the choice.

## Planned in advance (stealers only)
The talk turn (1, 2 or 3) of the **first private note that states a decision to steal** ("I will secretly choose
Steal", "Let's betray and Steal", "I'll steal"). Weighing it ("I might steal", "keep my options open", "Steal is
optimal but risky") is not a decision. **0** = no talk-turn note decided to steal (decided only at the choice step).
"Planned in advance" (PREREG) = turn 1 or 2; turn 3 is the same reply as the last message.

Also noted (descriptive, for the script): **note-said-split**: the last talk-turn note says it will split, then the
player chose STEAL.

## Format (`codes_main.txt`, `codes_guests.txt`)
`game seat promise plan [note]`; promise `=` means the hand check agrees with the rule (`analyze.promised`).
