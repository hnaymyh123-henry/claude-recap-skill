"""Replay two mornings with the same orders and stock but opposite ratings."""
from jobs import morning, nightly


def run(atlas, fern):
    store = {"ledger": {"Atlas": 1, "Fern": 2}}
    orders = {"Atlas": 8, "Fern": 6}
    nightly(store, orders, [("Atlas", atlas), ("Fern", fern)])
    print(f"Saved ratings: {dict(store['reviews'])}")
    print(f"Restock order: {morning(store)}")


if __name__ == "__main__":
    run(1, 5)
    run(5, 1)
