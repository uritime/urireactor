"""Use real SQLite locks, expiring SQLite's wait immediately only in the test connections."""

import sqlite3
from contextlib import closing, contextmanager
from unittest.mock import Mock, patch

from test_reactor import Base, SECOND, STREAM, event, grant, instant


class ContentionTests(Base):
    @contextmanager
    def competing_writer(self, *, release=True, elapsed=0):
        connect = sqlite3.connect
        failures = []

        class Connection(sqlite3.Connection):
            def execute(db, statement, *args):
                try:
                    return super().execute(statement, *args)
                except sqlite3.OperationalError:
                    failures.append((statement, db))
                    self.now += elapsed
                    if release:
                        holder.rollback()
                    raise

        def open_connection(path, *, timeout, isolation_level):
            self.assertEqual(timeout, 10)
            return connect(path, timeout=0, isolation_level=isolation_level, factory=Connection)

        with closing(connect(self.path, isolation_level=None)) as holder:
            with patch.object(sqlite3, "connect", open_connection):
                yield holder, failures
        for _, connection in failures:
            with self.assertRaises(sqlite3.ProgrammingError):
                connection.execute("SELECT 1")

    def test_locked_setup_and_writer_acquisition_retry_before_change(self):
        for mode, statement in (("EXCLUSIVE", "PRAGMA synchronous=FULL"), ("IMMEDIATE", "BEGIN IMMEDIATE")):
            with self.subTest(mode=mode), self.competing_writer() as (holder, failures):
                holder.execute("BEGIN " + mode)
                change = Mock(side_effect=lambda db: db.execute("PRAGMA synchronous").fetchone()[0])
                self.assertEqual(self.reactor._write(change), 2)
                change.assert_called_once()
                self.assertEqual([sql for sql, _ in failures], [statement])

    def test_persistent_lock_is_bounded_and_leaves_no_effect(self):
        self.reactor.accept(event())
        with self.competing_writer(release=False) as (holder, failures):
            holder.execute("BEGIN IMMEDIATE")
            with self.assertRaisesRegex(sqlite3.OperationalError, "database is locked"):
                self.step()
            self.assertEqual(len(failures), 3)
        self.assertEqual((self.state(), self.calls), ("waiting", []))
        self.assertEqual(self.step()["data"]["attempt"], 1)

    def test_grant_must_still_cover_start_after_waiting(self):
        self.reactor.accept(event())
        with self.competing_writer(elapsed=SECOND) as (holder, failures):
            def short_grant(request, plan):
                holder.execute("BEGIN IMMEDIATE")
                return grant(request, plan, expires_at=instant(self.now + SECOND))

            provider = Mock(side_effect=short_grant)
            receipt = self.step(grant=provider)
            provider.assert_called_once()
            self.assertEqual(len(failures), 1)
        self.assertEqual(receipt["data"]["gap"]["property"], "reaction.grant")
        self.assertEqual((receipt["data"]["attempt"], self.calls), (0, []))

    def test_lost_answer_is_never_replayed_when_receipt_writer_is_busy(self):
        self.reactor.accept(event())
        with self.competing_writer() as (holder, failures):
            def act(_plan, key):
                self.calls.append(key)
                holder.execute("BEGIN IMMEDIATE")
                raise sqlite3.OperationalError("database is locked")

            self.assertEqual(self.step(harness=act)["data"]["state"], "unknown")
            self.assertEqual(len(failures), 1)
        self.reactor = self.open()
        self.assertIsNone(self.step(harness=act))
        self.assertEqual(self.state(), "unknown")
        self.assertEqual(self.calls, [event()["id"]])

    def test_commit_conflict_does_not_repeat_the_change(self):
        with self.competing_writer() as (holder, failures):
            holder.execute("BEGIN")
            holder.execute("SELECT uri FROM stream").fetchall()
            change = Mock(side_effect=lambda db: db.execute("DELETE FROM stream"))
            with self.assertRaisesRegex(sqlite3.OperationalError, "database is locked"):
                self.reactor._write(change)
            change.assert_called_once()
            self.assertEqual([sql for sql, _ in failures], ["COMMIT"])
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT uri FROM stream").fetchall(), [(STREAM,)])

    def test_busy_inside_a_change_is_not_retried(self):
        change = Mock(side_effect=sqlite3.OperationalError("database is locked"))
        with self.assertRaisesRegex(sqlite3.OperationalError, "database is locked"):
            self.reactor._write(change)
        change.assert_called_once()

    def test_connect_can_be_busy_before_a_connection_exists(self):
        error = sqlite3.OperationalError("database is locked")
        if hasattr(sqlite3, "SQLITE_BUSY_RECOVERY"):
            error.sqlite_errorcode = sqlite3.SQLITE_BUSY_RECOVERY
        with patch.object(sqlite3, "connect", side_effect=[error, sqlite3.connect(self.path, isolation_level=None)]):
            self.assertEqual(self.reactor.recover(), [])

    def test_unrelated_open_errors_propagate_immediately(self):
        error = sqlite3.OperationalError("database table is locked")
        if hasattr(sqlite3, "SQLITE_LOCKED"):
            error.sqlite_errorcode = sqlite3.SQLITE_LOCKED
        with patch.object(sqlite3, "connect", side_effect=error) as connect:
            with self.assertRaises(sqlite3.OperationalError) as caught:
                self.reactor.recover()
            self.assertIs(caught.exception, error)
            connect.assert_called_once()
