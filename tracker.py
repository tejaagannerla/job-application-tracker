"""A small SQLite-backed job application tracker with a command-line UI."""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from datetime import date
from pathlib import Path
from typing import Any

STATUSES = ("saved", "applied", "assessment", "interview", "offer", "rejected", "withdrawn")


def connect(db_path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            location TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'applied'
                CHECK (status IN ('saved','applied','assessment','interview','offer','rejected','withdrawn')),
            applied_date TEXT NOT NULL,
            deadline TEXT NOT NULL DEFAULT '',
            link TEXT NOT NULL DEFAULT '',
            notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    return connection


def add_application(connection: sqlite3.Connection, **values: Any) -> int:
    values.setdefault("applied_date", date.today().isoformat())
    columns = ["company", "role", "location", "status", "applied_date", "deadline", "link", "notes"]
    cursor = connection.execute(
        f"INSERT INTO applications ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
        [values.get(column, "") for column in columns],
    )
    connection.commit()
    return int(cursor.lastrowid)


def list_applications(
    connection: sqlite3.Connection,
    status: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM applications WHERE 1=1"
    params: list[str] = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if search:
        query += " AND (company LIKE ? OR role LIKE ? OR location LIKE ?)"
        params.extend([f"%{search}%"] * 3)
    query += " ORDER BY applied_date DESC, id DESC"
    return [dict(row) for row in connection.execute(query, params)]


def update_status(connection: sqlite3.Connection, application_id: int, status: str) -> bool:
    cursor = connection.execute(
        "UPDATE applications SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (status, application_id),
    )
    connection.commit()
    return cursor.rowcount > 0


def delete_application(connection: sqlite3.Connection, application_id: int) -> bool:
    cursor = connection.execute("DELETE FROM applications WHERE id = ?", (application_id,))
    connection.commit()
    return cursor.rowcount > 0


def statistics(connection: sqlite3.Connection) -> dict[str, int]:
    counts = {status: 0 for status in STATUSES}
    for row in connection.execute(
        "SELECT status, COUNT(*) AS total FROM applications GROUP BY status"
    ):
        counts[row["status"]] = row["total"]
    counts["total"] = sum(counts[status] for status in STATUSES)
    return counts


def print_applications(rows: list[dict[str, Any]]) -> None:
    if not rows:
        print("No applications found.")
        return
    for row in rows:
        deadline = f" | deadline: {row['deadline']}" if row["deadline"] else ""
        print(
            f"#{row['id']} {row['company']} - {row['role']} "
            f"[{row['status']}] applied {row['applied_date']}{deadline}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track job applications in SQLite.")
    parser.add_argument("--db", default="applications.db", help="SQLite database path")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add = subparsers.add_parser("add", help="Add an application")
    add.add_argument("company")
    add.add_argument("role")
    add.add_argument("--location", default="")
    add.add_argument("--status", choices=STATUSES, default="applied")
    add.add_argument("--applied-date", default=date.today().isoformat())
    add.add_argument("--deadline", default="")
    add.add_argument("--link", default="")
    add.add_argument("--notes", default="")

    listing = subparsers.add_parser("list", help="List applications")
    listing.add_argument("--status", choices=STATUSES)
    listing.add_argument("--search")

    update = subparsers.add_parser("update", help="Update an application status")
    update.add_argument("id", type=int)
    update.add_argument("status", choices=STATUSES)

    delete = subparsers.add_parser("delete", help="Delete an application")
    delete.add_argument("id", type=int)

    subparsers.add_parser("stats", help="Show application counts by status")

    export = subparsers.add_parser("export", help="Export applications to CSV")
    export.add_argument("output", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    connection = connect(args.db)
    try:
        if args.command == "add":
            application_id = add_application(
                connection,
                company=args.company,
                role=args.role,
                location=args.location,
                status=args.status,
                applied_date=args.applied_date,
                deadline=args.deadline,
                link=args.link,
                notes=args.notes,
            )
            print(f"Added application #{application_id}: {args.company} - {args.role}")
        elif args.command == "list":
            print_applications(list_applications(connection, args.status, args.search))
        elif args.command == "update":
            if not update_status(connection, args.id, args.status):
                print(f"No application found with id {args.id}.", file=sys.stderr)
                return 1
            print(f"Application #{args.id} moved to {args.status}.")
        elif args.command == "delete":
            if not delete_application(connection, args.id):
                print(f"No application found with id {args.id}.", file=sys.stderr)
                return 1
            print(f"Deleted application #{args.id}.")
        elif args.command == "stats":
            for status, total in statistics(connection).items():
                print(f"{status}: {total}")
        elif args.command == "export":
            rows = list_applications(connection)
            with args.output.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=list(rows[0]) if rows else ["id"])
                writer.writeheader()
                writer.writerows(rows)
            print(f"Exported {len(rows)} applications to {args.output}.")
    finally:
        connection.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
