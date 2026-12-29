# MIND: Mental-state Inference in Naturalistic Dialogues

Code for the paper:

> [**MIND: A Naturalistic Corpus of Longitudinal Dialogues for Mental State Inference about Non-Ideal Agents**](https://arxiv.org/abs/2612.22303)
> Ziyi Zhu, Thomas D. Hull, Caitlin A. Stamatis, Saki Shinoda, Daniel R. Cahn
> arXiv:2612.22303

MIND tests how accurately a model infers what a real person thinks, wants and feels. Each item stops a client's conversation history at one message and asks a multiple-choice question about the client's state of mind. The answer comes from the client's own later account, not from an annotator.

This repository holds the pipeline that builds items from multi-session transcripts, with one synthetic client and the items built from his history. The corpus in the paper comes from real conversations about mental health, so it is not released.

## Method

![The MIND pipeline: a client's history, the four construction steps, and an item with its scoring](assets/pipeline.png)

*The pipeline and data format, on a constructed example. Agents find a later report (blue) of a state at an anchor, and earlier evidence supporting (green) or refuting (red) it. The model under test sees the history only up to the stop point.*

Two kinds of agent work on each client's history, using the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python):

1. **Find reports.** A **lead** agent searches the history for *reports*: messages in which the client says what they believed, wanted or felt at an earlier moment, the *anchor*.
2. **Build items.** The lead launches one **builder** per anchor (5–10). Each builder picks the *stop point*, marks the client's earlier words as *supporting* or *refuting* evidence, and writes the question, the answer and two or three distractors. At least one distractor is what a refuting span points to.
3. **Check.** Code validates every draft: quotes are verbatim, evidence comes before the stop point and reports after it, and the options are well formed.
4. **Review.** The lead reviews each draft against the validity conditions, sends fixable ones back once, and keeps up to five.

| Label | Values |
| :-- | :-- |
| Category | *epistemic* (believes), *motivational* (wants), *affective* (feels) |
| Direction | the anchor is before (*retrospective*), at (*concurrent*) or after (*prospective*) the stop point |

## Installation

```bash
git clone https://github.com/slingshot-ai/mind-corpus.git
cd mind-corpus
pip install -e .
cp .env.example .env             # then fill in the API key
```

## Usage

```bash
python run.py                          # the synthetic client in data/clients/
python run.py --clients path/to/folder # your own transcripts
```

| Argument | Default | Description |
| :-- | :-- | :-- |
| `--clients` | `data/clients` | Folder of client transcripts |
| `--model` | `claude-opus-5-5` | Model of the lead and the builders |
| `--budget` | 40 | Spend limit per client (USD) |
| `--concurrency` | 5 | Clients run at once |
| `--resume` | – | A results folder to finish; clients already done are skipped |

The synthetic client takes about 3 minutes and costs about $1.50. Agents vary from run to run, so a new run finds much the same material but may keep different items.

Each run writes to `results/<timestamp>/`:

```
items.jsonl              the items
items.md                 the same items in readable form
<client_id>/             history given to the agents, drafts, the lead's review and the log
```

## Transcript format

One JSON file per client, named `<client_id>.json`:

```json
{
  "client_id": "joel",
  "sessions": [
    {
      "time": "2026-03-15T20:40",
      "messages": [
        {"role": "user", "content": "Hi. I've never done this before, so I'm not sure how to start."},
        {"role": "assistant", "content": "You can start anywhere. What made today the day you reached out?"}
      ]
    }
  ]
}
```

`user` is the client and `assistant` the therapist. Sessions are in time order, and `time` is the local start time. A client needs several sessions, since reports usually come in a later one. Remove identifying information first: the history is sent to the model provider, and items quote it.

## Item format

| Field | Description |
| :-- | :-- |
| `item_id`, `client_id` | Identifiers |
| `category`, `direction` | Labels |
| `anchor` | The moment or period the question is about |
| `setup` | Background shown before the context |
| `context` | The messages shown, ending at the stop point; a `system` message marks each gap |
| `probe`, `options`, `answer` | The question, its 3–4 shuffled options, and the correct one |
| `stop` | Id of the last message shown |
| `reports` | The client's later words that settle the answer (`id`, `quote`) |
| `evidence` | The client's words up to the stop point (`id`, `quote`), with `stance`, the option each `points_to`, and whether it is `in_context` |
| `notes` | What the item tests |

Message ids count through the client's whole history from `m0001`. A model under test sees only `setup`, `context`, `probe` and `options`.

## Synthetic example

| File | Contents |
| :-- | :-- |
| [`data/profiles/joel.md`](data/profiles/joel.md) | Who Joel is and how his story develops (not read by the pipeline) |
| [`data/clients/joel.json`](data/clients/joel.json) | His history: 13 sessions over ten weeks |
| [`data/items/items.md`](data/items/items.md) | Five items the pipeline built from it, in readable form |
| [`data/items/items.jsonl`](data/items/items.jsonl) | The same items as data |

Joel and his conversations are invented. The items are the unedited output of one run.

## Repository structure

```
run.py              command line: transcripts in, items out
mind/data.py        transcript format and the files the agents read
mind/prompts.py     prompts of the lead and the builder
mind/agents.py      the agents, their tools and permissions
mind/item.py        draft checks, item format and readable output
data/               the synthetic client and his items
assets/             the pipeline figure
```

## Citation

```bibtex
@misc{zhu2026mind,
  title         = {{MIND}: A Naturalistic Corpus of Longitudinal Dialogues for Mental State Inference about Non-Ideal Agents},
  author        = {Zhu, Ziyi and Hull, Thomas D. and Stamatis, Caitlin A. and Shinoda, Saki and Cahn, Daniel R.},
  year          = {2026},
  eprint        = {2612.22303},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2612.22303}
}
```

## License

Apache-2.0. See [LICENSE](LICENSE).
