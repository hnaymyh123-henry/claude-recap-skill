"""Minimal, in-memory data flow for the fictional ShelfMind bookstore."""


def nightly(store, orders, reviews):
    store["sales"] = dict(orders)
    store["reviews"] = list(reviews)


def morning(store):
    sales = store["sales"]
    ledger = store["ledger"]
    return sorted(
        (book for book in sales if ledger[book] < sales[book]),
        key=sales.get,
        reverse=True,
    )
