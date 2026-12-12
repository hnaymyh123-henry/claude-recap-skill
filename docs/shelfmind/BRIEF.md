# What was option 2?

Option 2 meant using both sales and customer reviews. The morning job still ranks books by sales alone.

*Worked example from Codex, based on the March 14 handoff for the fictional ShelfMind bookstore. The notes do not give an exact return time.*

## The project

ShelfMind recommends books to restock each morning. The team is rehearsing the process for 14 nights before launch.

## The decision

“A book can sell well and still disappoint readers.” On March 11, the owner chose the second proposal in the [planning chat](HANDOFF.md) to account for both signals.

## How it works today

```text
Nightly import
  ├── Reviews (new) → stored, never read by morning()
  └── Sales
        ↓
Morning job ← stock ledger
        ↓
Shortlist books with low stock, then rank by sales
```

In [jobs.py](jobs.py), `nightly()` saves reviews. The only inputs to `morning()` are sales and the stock ledger.

## Where we left off

- The handoff reports day 9 of 14. The schedule has not been independently verified.
- Review collection is in place. The ranking change is still open.

## Next step

The code stores feedback without using it to rank books. Start a separate branch and add a test where ratings should change the order. That keeps tonight’s rehearsal intact. Before changing the ranking rule, agree on when poor reviews should outweigh higher sales.

I can keep a decision log in `docs/RECAP.md` for future recaps if you want one. Should we start with the ranking test?
