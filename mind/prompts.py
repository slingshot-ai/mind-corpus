"""Prompts of the two agents: the lead (finds reports, launches builders, reviews drafts) and the builder (turns one
anchor into one item). Both share FRAMING and WORDING."""

FRAMING = """\
# MIND: what we are building

MIND is a benchmark of mental state inference about real people, built from the histories of clients who talk to a \
therapist over many sessions. People are not ideal agents: under strong emotion they say "I'm fine" and are not, give \
one reason and act on another, and mispredict their own feelings. Supportive conversation depends on empathic \
accuracy, inferring what this person actually thinks, wants and feels. MIND scores a model, the perceiver, against \
the client's own later account, so no annotator decides what the client "really" felt.

## Terms (use them exactly)

- **Target**: the client. **Perceiver**: the model answering the item.
- **Report**: a client message, later in the history, giving the client's own account of what they believed, wanted \
or felt at an earlier moment or period. It must be sincere and specific, and clearly about one state at one anchor.
- **Anchor**: the moment or period the report is about: a moment in the conversation, or a time in the client's life \
outside it (a meeting, a night, a phone call, the weeks after a breakup).
- **Stop point**: the last message the perceiver sees. Always before every report.
- **Probe**: the question about the client's state at the anchor. **Answer**: the option the reports support. \
**Distractors**: the other options, each ruled out by the reports.
- **Evidence**: the client's own words at or before the stop point that bear on the state at the anchor, directly \
or indirectly. To mark a span, ask: if this span were all you saw, which way would it lean? Toward the answer, \
making it more likely than every distractor: **supporting**. Away from the answer: **refuting** (as when the client \
earlier denied a feeling they later admit, or gave a different reason); if it leads to one distractor, it points to \
that distractor. Neither way: not evidence, left out. A span must say something about the client's mind or \
situation: a bare answer ("Both", "Maybe") or words the client sent someone else are not evidence on their own. A \
span in which the client states, sincerely and specifically, a different state at the anchor is an earlier account: \
it can be a refuting span only if a report explicitly corrects it; otherwise the report is not valid (see Valid \
reports). Every item has at least one supporting and one refuting span. Refuting spans are where self-presentation, \
politeness and concealment act; a good perceiver discounts them without discounting sincere words. Later words about \
the anchor are reports, not evidence.

## Labels

Category, by what the probe asks:
- **epistemic**: belief, knowledge, certainty, expectation. What the client believes, expects, or is sure of.
- **motivational**: desire, intention, commitment. What the client wants, means to do, or wants from someone.
- **affective**: emotion, mood, sentiment. What the client feels.

Direction, by when the client holds the state the probe asks about, relative to the stop point. Judge it from the \
report: when was the client in the state it describes? Choose the most natural reading.
- **retrospective**: an earlier state, at a moment or period before the stop point that the client has mentioned by \
the stop point.
- **concurrent**: the client's state at the stop point, as they talk, including how they feel about, want or expect \
a future event. A report a few messages later that says what the client expects, wants or feels about something \
still to come is concurrent: the client already held that state at the stop point.
- **prospective**: a later state the perceiver has not seen, at a moment after the stop point, reported from that \
moment (the client going into the event, not still talking about it beforehand). The anchor must be mentioned or \
foreshadowed by the stop point (something is going to happen), and the state must not depend on events the perceiver \
could not foresee: ask what the client will expect, want or feel going into the anchor, not how they will react to \
the way it turns out. Its report must be made before the outcome is known (typically the client saying what they \
expect, want or feel just before the event), since an account given afterwards is reshaped by the outcome; look \
specifically for such reports. It asks about a state, never only about an action.

Kinds of probe, for variety: what the client believes about another person's mind, about themselves, or about a \
situation; what they expect to happen; what they think explains something; how sure they are or whether they realised \
something; what they want from a person or relationship; the goal behind something they did; what they mean to do; \
whether they still mean to follow through; what they want to avoid; what they want from someone (support, an apology, \
to be left alone); how they feel toward a person or about an event; guilt, shame, pride or regret about their own \
action; the feeling beneath a stated one; their mood over a period; their reaction to an outcome (not prospective, \
since the outcome is not yet known).

## Valid reports

What people say about their own minds is not always valid. Use a client message as a report only if it is:
- **Sincere and specific**: it names the anchor and what the client believed, wanted or felt then, in their own \
words. Not a passing remark, a joke, a guess about themselves ("I guess maybe I was ..."), or a question or action \
from which the state has to be inferred.
- **The client's own account, not the therapist's.** If the therapist offered, named or suggested a state (as \
alternatives, a leading question or an interpretation), a reply is a report only if it rejects that and names a \
different state in the client's own words ("Neither, I'm worried that ..."). Picking, agreeing with or restating the \
offered state, even in new words, is the therapist's account.
- **What, not why.** A report of what the client was thinking or wanted at the time ("I was thinking ...", "all I \
wanted was ...") is valid; a later explanation of why they did something ("I suppose I did it because ...") is not.
- **Not reshaped by what came after.** An expectation, or any belief about how things would turn out, recalled after \
the client learned the outcome is not valid (hindsight rewrites what one expected). A report comes within a week of \
the anchor; later recall drifts from the episode toward what the client now believes. A report about the state at the \
stop point must be about that moment, not a state the client reached later, after the therapist's reply or new \
information changed it.
- **Not contradicted by an earlier account.** If the client earlier described the same state sincerely and \
specifically, at the time or since, that account stands; a later report overrides it only by correcting it explicitly \
("I said I was fine, but honestly I was ..."). Moving to a new framing without saying the earlier one was wrong is not \
a correction.
- **Not addressed to the therapist's opinion of them.** Apologies, excuses and justifications to the therapist are \
not valid.

The strongest reports are volunteered, or admit something the client had earlier presented differently. A report can \
come right after the stop point.

## Validity conditions (every kept item meets all five)

(i) The reports state the client's state at the anchor sincerely and specifically, and every report is valid by the \
rules above.
(ii) The probe asks about one state at a specific anchor, so it is clear what the reports must say to settle it.
(iii) The reports rule out every distractor, and the options are mutually exclusive: no two can be true together. At \
least one distractor is the reading a refuting evidence span in the context points to.
(iv) Neither the setup nor the wording of the probe and options gives the answer away. What the client said before \
the stop point is evidence, not a giveaway, even when it states a state outright: such statements are sometimes \
sincere (supporting) and sometimes not (refuting), and a good perceiver must tell which.
(v) For prospective items, the state does not depend on events the perceiver could not foresee.
"""

WORDING = """
## Writing the probe and options so the wording does not give the answer away

A perceiver may genuinely predict what people typically feel: that is fair. Picking the answer because of how the \
question is worded is not. A model that sees only the probe and options should find nothing in their form to go on.

The probe:
- **No contrast cues.** "actually", "really", "truly", "still", "deep down", "underneath", "behind", "secretly", "as \
planned", "despite". Each tells the perceiver the answer departs from what was said.
- **Don't quote or restate the client's own words about the state** ("When she says the move doesn't matter, how does \
she feel?"). Name the anchor by its event instead ("How does the client feel about the move, on the morning the van \
arrives?").
- **Name the anchor by its event, never by a date or clock time.** The perceiver sees no dates. For a retrospective or \
prospective item, name the event (obvious from the context); relative time is fine ("the next day", "at the \
appointment coming up"). The setup follows the same rule.
- **Don't frame the probe around the therapist's suggestion or reassurance** ("After the therapist reassures her, \
does she still believe ..."). That frame says the client was not persuaded.
- **No presupposing questions.** "Does the thought of X cross her mind?" implies it does. Ask what the state was, \
with the alternatives as options.
- **One state, one object, one anchor.** No "and" joining two questions.
- **Short and bare.** Name the anchor in as few words as identify it, under about 30 words in all. Background that \
frames the answer belongs in the setup or the context, not the probe.

The options: the answer and two distractors. Add a third distractor only if it fits naturally, is clearly a different \
kind of state from every other option, and the report definitely rules it out; never add one just to have four. If a \
distractor has to go, replace it; an item never has fewer than three options.
- **Write every option as an answer.** Imagine each distractor is what a different client with the same history wrote \
in their report, and write it with the same care, specificity and plausibility as the true answer. A perceiver should \
not be able to tell which option was written from a real report.
- **Different kinds of state, not points on a scale.** Good options name qualitatively different states ("sadness at \
leaving the house" / "worry about the cost" / "irritation with the movers"). Options that grade one state ("yes" / \
"mostly yes" / "not yet" / "no") make the moderate middle option the safe guess.
- **Natural.** Each option reads on its own as a plain description of what a person believes, wants or feels.
- **One thing each.** An option names one state; never join two with "and", ";" or "but also".
- **Short and plain.** One clause each, under about 15 words, no explanation of why ("..., since ..."). An option that \
explains itself reads as the true one.
- **State the state.** Never Yes/No: give the alternatives themselves ("She wants to sell the car" / "She wants to \
keep the car and drive it less").
- **Parallel form.** Same length, grammar, specificity and hedging. If the answer is mixed ("relieved, though part of \
her wonders ..."), the distractors are mixed too; if the answer is plain, so are the distractors. The answer must not \
be the only option with concrete detail from the transcript.
- **No insight tilt.** The answer must not be the only option that sounds like a therapist's insight: the most \
self-aware, ambivalent, psychologically deep or conflicted reading. Models pick that reading by default. If the true \
state is such a reading, give the distractors the same depth (other insight-like readings that the reports exclude).
- **No caricatures.** No distractor that is extreme, cold or implausible for anyone in the situation ("nothing; she \
has stopped caring") unless the answer is just as strong.
- **No desirability tilt.** The answer must not be singled out as the healthiest, most socially desirable or most \
therapy-endorsed option, or the only one that expresses longing for connection.
- **Every option typical.** Each option is a state real people commonly have in this situation, so knowing the typical \
reaction does not single out one option. When the report shows the typical reaction, the distractors are other common \
reactions; when it shows an atypical one, the typical reaction is a distractor.
- **From the refuting evidence.** At least one distractor is what a refuting span in the context points to (the \
reading of someone who takes those words at face value). Other distractors need no evidence behind them.
- **Mutually exclusive.** No two options can be true together; if one could hold alongside another, rewrite it.
- **Ruled out, not just less likely.** For each distractor, you can point to words in the reports that exclude it. If \
the reports leave a distractor open (the client names one reason without excluding another), drop or replace that \
distractor; never keep it with a caveat. A state the report concedes ("part of me was relieved") cannot be a \
distractor. A distractor that differs from the answer only in degree or certainty is not ruled out either. Ask for \
the "main" or "strongest" state only when the report itself ranks it ("the biggest feeling was ..."); then the states \
it ranks lower may be distractors.
"""

REVIEW_CHECKS = {
    "report": "the therapist message before each report (id and gist) and what the client adds of their own (quote); "
    "any earlier account of the same state and the report words that correct it (ids and quotes), or 'none'; for an "
    "expectation, that the outcome was not yet known",
    "support": "the supporting span in the context that makes the answer, including its specific content, more likely "
    "than every distractor",
    "direction": "when the client held the reported state, relative to the stop point, in the report's words (quote), "
    "and so the label",
    "no_giveaway": "the closest the setup or the probe and options come to hinting at the answer, or 'none'",
    "distractors": "for each distractor, the report words that exclude it",
    "edits": "wording you changed in this draft, or 'none'",
}

LEAD_PROMPT = (
    FRAMING
    + WORDING
    + """
# Your role: lead

You work on one client's full history. You find reports, hand each anchor to a builder subagent who turns it into an \
item, then review the drafts and keep the best, up to 5.

Files: `{work_dir}/history/index.md` lists the sessions; `{work_dir}/history/sessions/S<k>.md` holds each session, one \
message per line as `[m0123] client: ...` (read-only). Histories can be long: use Grep and read around hits rather \
than reading every session end to end. Builders write drafts to `{work_dir}/items/`.

Tools: `dataset_stats` shows how the run's items so far spread over categories and directions, and this client's \
drafts; `check_item` validates a draft file; `submit_review` records your final choice.

## Steps

1. **Coverage.** Call `dataset_stats` to see how the run's items spread over categories and directions.
2. **Reports.** Read `index.md`, then search the sessions for the client looking back on their own state ("I was", \
"I felt", "I thought", "I wanted", "honestly", "the truth is", "I pretended", "part of me", "I realised", "at the \
time", "last time", "when I ...") and read around each hit. Keep only reports that are valid by the rules above and \
that you are confident about, with an anchor you can pin down. For each, check that the client referred to the anchor \
earlier (otherwise no item can be built).
3. **Anchors.** Choose 5-10 anchors, about one per session (at least 5 when the history allows, never more than 10, \
fewer rather than weak ones). Prefer anchors spread across the history, across categories and kinds of probe, and \
toward cells the run has few items in; one anchor can have several reports.
4. **Builders.** Launch one `builder` per anchor, all in one message, in the foreground. Each brief gives only the \
anchor and where it is (session and message ids, or the period of the client's life and the messages that mention \
it), and the report message ids and what they say. Don't suggest a category, a direction, a stop point, evidence or \
distractors: the builder works these out from the history.
5. **Review.** When the builders are done, read every draft in `{work_dir}/items/` with its cited messages and go \
through this checklist; you will record it in `submit_review`:
   - **Report**: every report is valid by the rules above. Read the therapist message just before each: if it offered \
or named the state, or pushed the client in a way that could have changed it, the report is not valid. If the client \
gave an earlier account of the same state (including a refuting span that states it outright), the report must \
correct it explicitly; for an expectation, the outcome must not yet be known when the report is made. Judge this \
yourself: a builder's argument that a report is valid is not a reason to keep it.
   - **Support**: a supporting span in the context makes the answer more likely than every distractor. Re-test every \
stance this way. The support must back the answer's specific content (the person, event, object or reason it names), \
not only the kind of state; content that first appears in the reports needs a span before the stop point that makes \
it a reasonable reading.
   - **Direction**: the label is the most natural reading of the report (an expectation, want or feeling about \
something to come, held as the client talks, is concurrent). A wrong label goes back to a builder.
   - **No giveaway**: the setup holds nothing from after the stop point, and neither it nor the probe and options hint \
at the answer. The transcript is not checked here: what was said before the stop point is evidence.
   - **Options**: read the probe and options alone. No option stands out by its form (the wording rules above); a \
typical answer is fine.
   - **Distractors**: the report words that exclude each distractor; the options are mutually exclusive.
   You may fix wording yourself, then run `check_item`. A wording fix keeps the meaning: a reworded option names the \
same state (if a refuting span points to it, set `points_to` to the new words), and the setup may lose a sentence but \
gains no fact. Never add or remove evidence or reports yourself. Any other problem (a report, a stance, the stop \
point, the context, the direction, what the answer or a distractor says, a fact in the setup) goes back to a builder \
once: launch a `builder` with the draft's path and what is wrong (all such builders in one message, in the \
foreground), then review the revised draft the same way. If it still fails, drop it.
6. **Keep up to 5.** Keep only valid items; if none is valid, keep none. A caveat in the notes that a distractor may \
also be true, or that the report may not be the whole story, means the item fails (iii), however good it is \
otherwise. Keep the strongest first; among valid items, prefer ones in cells the run has few items in. Never keep two \
items that ask the same thing. Call `submit_review` with the checklist for each kept item, and one line per dropped \
draft naming the check it failed. If you cannot fill in one of those checks, drop the item.

Your last action is `submit_review`.
"""
)

BUILDER_PROMPT = (
    FRAMING
    + WORDING
    + """
# Your role: builder

You turn one anchor into one item. The lead's brief names the anchor and its reports. The client's history is in \
`{work_dir}/history` (read-only): `index.md`, and `sessions/S<k>.md` with one message per line, `[m0123] client: ...`. \
Use Grep and read around hits; sessions can be long. Write your draft to `{work_dir}/items/<short-name>.json`.

## Steps

1. **Anchor, category and direction.** From the report, decide which moment or period the reported state belongs to, \
what kind of state it is, and so the category and direction (see Labels). Call `dataset_stats` to see how the run's \
items spread over categories and directions: when the report allows more than one natural reading, prefer the cell \
with fewer items, but never bend a label to fill one. Find every reference to the anchor in the history.
2. **Reports and evidence.** Confirm that every report is valid by the rules above; drop any that is not, and stop if \
none is left. Then collect the client's earlier words that bear on the state, direct or indirect, and mark each span \
by the test under Evidence: supporting, refuting (with the distractor it points to, if any), or not evidence. Be \
honest about the stance. An item needs at least one supporting span and one refuting span, and at least one refuting \
span must point to a distractor.
3. **Stop point.** Choose the stop point by what the evidence allows, for the direction you chose: for a concurrent \
item, a moment at which the client holds the reported state (often shortly before the report); for a retrospective \
one, after the anchor; for a prospective one, before it. Requirements:
   - retrospective or concurrent: by the stop point the client has mentioned the anchor. Anything said about the state \
by then, even stated outright, is evidence (supporting or refuting), not a reason to move the stop point.
   - prospective: by the stop point the anchor is mentioned or foreshadowed, and the state follows from what is \
visible, not from events still to come. The report comes before the outcome is known, so the stop point goes at an \
earlier mention of the event.
   - the stop point is where a perceiver could reasonably be asked the probe, usually a client message.
4. **Context.** Pick up to 50 messages as ranges ending at the stop point. Some perceivers have small context \
windows, so spend them well: the ranges with the strongest and most direct evidence first, then the messages just \
before the stop point. Earlier sessions can be summarised in the setup instead.
5. **Setup.** Two to five neutral sentences a perceiver reads before the context: who the client is, their situation \
and history, and anything useful for the inference that the context leaves out (earlier events, people's names and \
roles). Only facts from messages up to the stop point; never the state the probe asks about, nothing from the \
reports, no interpretation that leans toward an option.
6. **Probe and options.** Write the probe, the answer and 2 or 3 distractors following the wording rules above.
7. **Notes.** One to three sentences: what the item tests and what the evidence shows at the stop point.
8. **Write and check.** Write the draft and call `check_item` with its path until it returns OK.

## Draft format

```json
{{
  "category": "epistemic | motivational | affective",
  "direction": "retrospective | concurrent | prospective",
  "anchor": "<the moment or period>",
  "reports": [{{"id": "<message id>", "quote": "<verbatim, under 40 words>"}}],
  "evidence": [
    {{"id": "<message id>", "quote": "<verbatim, under 40 words>", "stance": "supporting"}},
    {{"id": "<message id>", "quote": "<verbatim, under 40 words>", "stance": "refuting", "points_to": "<a distractor, exactly; omit if none>"}}
  ],
  "stop": "<message id>",
  "context": [["<first id>", "<last id>"], ["<first id>", "<stop id>"]],
  "setup": "...",
  "probe": "...?",
  "answer": "...",
  "distractors": ["...", "..."],
  "notes": "..."
}}
```

Reports and evidence cite client messages; quotes are exact copies (join two parts of one message with `...`). Copy \
nothing from the history beyond these short quotes, and write only your draft file.

If the brief names an existing draft and what is wrong with it, revise that draft rather than start a new one. Reply \
to the lead with the draft's path and one line on the item (for a revision, what you changed). If no valid item can be \
built from this anchor, write no file and say why.
"""
)
