"""
run_queries.py
Executes each labelled query block from queries.sql against ecommerce.db
and pretty-prints the results, so we can capture terminal-style screenshots.
"""

import sqlite3
import re
import sys

DB_PATH = "ecommerce.db"


def parse_blocks(sql_text):
    """Split queries.sql into (label, comment, sql) blocks based on
    '-- X#.' style labels."""
    lines = sql_text.splitlines()
    blocks = []
    current_label = None
    current_comment_lines = []
    current_sql_lines = []

    label_re = re.compile(r"^--\s*([A-F]\d+)\.\s*(.*)")

    def flush():
        if current_label and current_sql_lines:
            sql = "\n".join(current_sql_lines).strip()
            if sql:
                blocks.append((current_label, " ".join(current_comment_lines).strip(), sql))

    for line in lines:
        m = label_re.match(line.strip())
        if m:
            flush()
            current_label = m.group(1)
            current_comment_lines = [m.group(2)]
            current_sql_lines = []
        elif current_label:
            stripped = line.strip()
            if stripped.startswith("--"):
                current_comment_lines.append(stripped.lstrip("- ").strip())
            elif stripped:
                current_sql_lines.append(line)
    flush()
    return blocks


def fmt_table(cols, rows, max_rows=12):
    if not rows:
        return "(no rows returned)"
    widths = [len(c) for c in cols]
    shown = rows[:max_rows]
    for r in shown:
        for i, v in enumerate(r):
            widths[i] = max(widths[i], len(str(v)))
    def fmt_row(vals):
        return " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(vals))
    sep = "-+-".join("-" * w for w in widths)
    out = [fmt_row(cols), sep]
    for r in shown:
        out.append(fmt_row(r))
    if len(rows) > max_rows:
        out.append(f"... ({len(rows)} rows total, showing first {max_rows})")
    else:
        out.append(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")
    return "\n".join(out)


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    sql_text = open("queries.sql").read()
    blocks = parse_blocks(sql_text)

    log_lines = []
    for label, comment, sql in blocks:
        header = f"[{label}] {comment}"
        log_lines.append("=" * len(header))
        log_lines.append(header)
        log_lines.append("=" * len(header))
        log_lines.append("SQL:")
        log_lines.append(sql)
        log_lines.append("")
        # A block may contain multiple ';'-separated statements
        # (e.g. DROP VIEW; CREATE VIEW; SELECT ...). Execute each in turn,
        # and print the result set for every statement that returns rows.
        statements = [s.strip() for s in re.split(r";\s*(?:\n|$)", sql) if s.strip()]
        try:
            any_result = False
            for stmt in statements:
                cur.execute(stmt)
                if cur.description:
                    cols = [d[0] for d in cur.description]
                    rows = cur.fetchall()
                    log_lines.append("Result:")
                    log_lines.append(fmt_table(cols, rows))
                    log_lines.append("")
                    any_result = True
            conn.commit()
            if not any_result:
                log_lines.append("Result: statement(s) executed successfully.")
        except Exception as e:
            log_lines.append(f"ERROR: {e}")

        log_lines.append("")
        log_lines.append("")

    output = "\n".join(log_lines)
    with open("query_output.log", "w") as f:
        f.write(output)
    print(output)
    conn.close()


if __name__ == "__main__":
    main()
