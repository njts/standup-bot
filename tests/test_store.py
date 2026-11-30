from datetime import date

from standup.models import StandupUpdate

DAY = date(2023, 5, 2)


def make(user, day=DAY, chat_id=42, today="ship the release"):
    return StandupUpdate(chat_id=chat_id, user=user, day=day, yesterday="code review", today=today)


def test_saves_and_reads_back_a_day(store):
    store.save(make("Ana"))
    store.save(make("Ben"))
    store.save(make("Cy", chat_id=7))
    store.save(make("Ana", day=date(2023, 5, 1)))

    entries = store.for_day(42, DAY)

    assert [e.user for e in entries] == ["Ana", "Ben"]
    assert entries[0].today == "ship the release"
    assert entries[0].day == DAY


def test_a_second_update_replaces_the_first(store):
    store.save(make("Ana", today="first"))
    store.save(make("Ana", today="second"))

    assert [e.today for e in store.for_day(42, DAY)] == ["second"]


def test_counts_a_chats_updates(store):
    store.save(make("Ana"))
    store.save(make("Ben"))
    store.save(make("Cy", chat_id=7))

    assert store.count(42) == 2
    assert store.count(99) == 0


def test_purges_old_updates(store):
    store.save(make("Ana", day=date(2023, 1, 1)))
    store.save(make("Ben", day=date(2023, 4, 30)))

    removed = store.purge_older_than(90, today=DAY)

    assert removed == 1
    assert store.count(42) == 1
