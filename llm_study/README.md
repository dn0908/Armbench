# AI-agent study (exploratory)

**This is an exploratory study with off-the-shelf AI agents (chat apps), 3 runs per condition. It is not exactly replicable**: chat sessions were run by hand in the Claude, ChatGPT and Gemini apps (model versions and thinking modes as shown in the app are in `replies/log.csv`), with the apps' own system prompts and possibly hidden tools, no seeds, and no API access. Replies change over time and between sessions.

- `replies/<agent>/<condition>_rep<k>.md`: saved round-1 replies (20 designs on the easy task, 25 on the medium task); `*_feedback.md`: the round-2 message sent back (simulated results of the agent's own designs); `*_round2.md`: round-2 replies. Conditions: `easy_named` / `medium_named` (the prompt names the robot-arm problem, i.e. physics in the prompt) and `easy_obfuscated` (variables anonymised as x1..x5, objectives f1..f3, no physics vocabulary).
- `replies/log.csv`, `replies/log_round2.csv`: run logs (date, model version shown in the app, thinking mode, tool use as judged from the reply).
- `scores/`: parsing reports, repairs, per-run HV on the toy and MuJoCo evaluators, random/LHS/BO comparators, round-2 summaries, `numbers.md` (all numbers).
- Scoring code: `scripts/llm_chat_*.py`, `robot_arm_bench/llm_chat.py` (parser). Repair rule: clip to bounds, drop malformed entries, never invent designs.
- **Missing from this folder:** the verbatim round-1 prompt texts (`LLM_CHAT_PROMPTS.md` in the author's working folder) were not part of the project copy; add them to `prompts/` before publishing. The round-2 messages are included as `*_feedback.md`.
