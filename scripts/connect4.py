#!/usr/bin/env python3
"""
Interactive Connect Four Engine — Warm Noir Edition (Gold vs Crimson)
for GitHub Profile README.md powered by GitHub Actions.

Issue commands:
  - connect4|drop|<1-7>   Drops a disc into column 1..7
  - connect4|reset        Resets the board for a new match

Usage (in GitHub Actions):
  ISSUE_TITLE="connect4|drop|4" ISSUE_AUTHOR="octocat" \
    python scripts/connect4.py --readme README.md --reply-file connect4_reply.txt
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

ROWS = 6
COLS = 7

MARKER_START = "<!-- CONNECT4:START -->"
MARKER_END = "<!-- CONNECT4:END -->"
STATE_PREFIX = "<!-- CONNECT4_STATE:"
STATE_SUFFIX = " -->"

PIECE_EMPTY = "⬛"
PIECE_GOLD = "🟡"
PIECE_CRIMSON = "🔴"

PLAYER_META = {
    "G": ("Gold", PIECE_GOLD),
    "C": ("Crimson", PIECE_CRIMSON),
}


def empty_state() -> dict:
    return {
        "board": [["." for _ in range(COLS)] for _ in range(ROWS)],
        "turn": "G",
        "moves": 0,
        "last_player": None,
        "winner": None,  # None | "G" | "C" | "DRAW"
    }


def extract_state(readme_text: str) -> dict:
    pattern = re.compile(
        re.escape(STATE_PREFIX) + r"(\{.*?\})" + re.escape(STATE_SUFFIX),
        re.DOTALL,
    )
    match = pattern.search(readme_text)
    if not match:
        return empty_state()
    try:
        data = json.loads(match.group(1))
        if (
            isinstance(data.get("board"), list)
            and len(data["board"]) == ROWS
            and all(isinstance(r, list) and len(r) == COLS for r in data["board"])
            and data.get("turn") in ("G", "C")
        ):
            return data
    except json.JSONDecodeError:
        pass
    return empty_state()


def check_winner(board: list[list[str]], piece: str) -> bool:
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True
    # Vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r + i][c] == piece for i in range(4)):
                return True
    # Diagonal down-right
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True
    # Diagonal up-right
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return True
    return False


def is_board_full(board: list[list[str]]) -> bool:
    return all(board[0][c] != "." for c in range(COLS))


def drop_piece(state: dict, col_1_indexed: int, author: str) -> tuple[bool, str]:
    if state.get("winner"):
        return (
            False,
            "This match has already ended! Click **Start New Match** on the profile README to play again.",
        )

    if not (1 <= col_1_indexed <= COLS):
        return False, f"Invalid column `{col_1_indexed}`. Choose a column from `1` to `{COLS}`."

    col = col_1_indexed - 1
    board = state["board"]

    target_row = None
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == ".":
            target_row = r
            break

    if target_row is None:
        return False, f"Column **{col_1_indexed}** is already full! Please pick another column."

    turn = state["turn"]
    turn_name, turn_emoji = PLAYER_META[turn]
    board[target_row][col] = turn
    state["moves"] = int(state.get("moves", 0)) + 1
    state["last_player"] = author

    if check_winner(board, turn):
        state["winner"] = turn
        return (
            True,
            f"@{author} dropped {turn_emoji} (**{turn_name}**) in column **{col_1_indexed}** — **{turn_name} wins in {state['moves']} moves!**",
        )

    if is_board_full(board):
        state["winner"] = "DRAW"
        return (
            True,
            f"@{author} dropped {turn_emoji} (**{turn_name}**) in column **{col_1_indexed}** — the board is full, it's a **Draw!**",
        )

    next_turn = "C" if turn == "G" else "G"
    state["turn"] = next_turn
    next_name, next_emoji = PLAYER_META[next_turn]
    return (
        True,
        f"@{author} dropped {turn_emoji} (**{turn_name}**) in column **{col_1_indexed}**. Next turn: **{next_name}** {next_emoji}.",
    )


def issue_url(repo: str, title: str, body: str) -> str:
    query = urlencode({"title": title, "body": body})
    return f"https://github.com/{repo}/issues/new?{query}"


def render_board_markdown(state: dict, repo: str = "Inf-R/Inf-R") -> str:
    winner = state.get("winner")
    turn = state.get("turn", "G")
    moves = int(state.get("moves", 0))
    last_player = state.get("last_player")

    drop_body = (
        "Just click **Submit new issue**. Don't edit the title.\n\n"
        "The Connect Four bot will drop your piece and redraw the board automatically."
    )
    reset_body = (
        "Just click **Submit new issue**. Don't edit the title.\n\n"
        "The Connect Four bot will reset the board for a new Warm Noir match."
    )
    reset_link = issue_url(repo, "connect4|reset", reset_body)

    if winner == "DRAW":
        status_line = f"**Match Draw!** ({moves} moves) &nbsp;·&nbsp; [**Start New Match ↻**]({reset_link})"
    elif winner in PLAYER_META:
        w_name, w_emoji = PLAYER_META[winner]
        by = f" by **@{last_player}**" if last_player else ""
        status_line = (
            f"**{w_name} {w_emoji} Wins{by}!** ({moves} moves) &nbsp;·&nbsp; "
            f"[**Start New Match ↻**]({reset_link})"
        )
    else:
        t_name, t_emoji = PLAYER_META[turn]
        extra = f" &nbsp;·&nbsp; Last move: `@{last_player}`" if last_player else ""
        status_line = f"**Turn:** {t_name} {t_emoji} &nbsp;·&nbsp; Click a column number to drop a piece{extra}"

    header_cells = []
    for c in range(1, COLS + 1):
        if winner or state["board"][0][c - 1] != ".":
            header_cells.append(f" {c} ")
        else:
            url = issue_url(repo, f"connect4|drop|{c}", drop_body)
            header_cells.append(f" [**{c}**]({url}) ")

    lines = [
        MARKER_START,
        f"{STATE_PREFIX}{json.dumps(state, separators=(',', ':'))}{STATE_SUFFIX}",
        "",
        status_line,
        "",
        "|" + "|".join(header_cells) + "|",
        "|:" + ":|:".join(["-" for _ in range(COLS)]) + ":|",
    ]

    cell_map = {".": PIECE_EMPTY, "G": PIECE_GOLD, "C": PIECE_CRIMSON}
    for row in state["board"]:
        rendered = [f" {cell_map.get(cell, PIECE_EMPTY)} " for cell in row]
        lines.append("|" + "|".join(rendered) + "|")

    if not winner and moves > 0:
        lines.append("")
        lines.append(f"<sub>Moves played: `{moves}` &nbsp;·&nbsp; <a href=\"{reset_link}\">Reset board</a></sub>")

    lines.append("")
    lines.append(MARKER_END)
    return "\n".join(lines)


def update_readme_block(readme_path: Path, block: str) -> None:
    content = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END),
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Could not find {MARKER_START} ... {MARKER_END} markers in {readme_path}")
    updated = pattern.sub(block, content, count=1)
    readme_path.write_text(updated, encoding="utf-8")


def process_command(
    readme_path: Path,
    issue_title: str,
    author: str,
    repo: str,
) -> tuple[bool, str]:
    content = readme_path.read_text(encoding="utf-8")
    state = extract_state(content)

    parts = [p.strip() for p in issue_title.strip().split("|")]
    if len(parts) < 2 or parts[0].lower() != "connect4":
        return False, "Unrecognized Connect Four command format."

    action = parts[1].lower()
    if action == "reset":
        new_state = empty_state()
        block = render_board_markdown(new_state, repo=repo)
        update_readme_block(readme_path, block)
        return True, f"@{author} reset the Connect Four stage! **Gold** {PIECE_GOLD} goes first."

    if action == "drop" and len(parts) == 3 and parts[2].isdigit():
        col = int(parts[2])
        changed, message = drop_piece(state, col, author)
        if changed:
            block = render_board_markdown(state, repo=repo)
            update_readme_block(readme_path, block)
        return changed, message

    return False, "Invalid move command. Expected `connect4|drop|<1-7>` or `connect4|reset`."


def main() -> int:
    parser = argparse.ArgumentParser(description="Warm Noir Connect Four README engine")
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "Inf-R/Inf-R"))
    parser.add_argument("--title", default=os.environ.get("ISSUE_TITLE", ""))
    parser.add_argument("--author", default=os.environ.get("ISSUE_AUTHOR", "player"))
    parser.add_argument("--reply-file", type=Path, default=None)
    parser.add_argument("--init", action="store_true", help="Print initial empty board block")
    args = parser.parse_args()

    if args.init:
        print(render_board_markdown(empty_state(), repo=args.repo))
        return 0

    changed, msg = process_command(args.readme, args.title, args.author, args.repo)
    print(msg)

    if args.reply_file:
        args.reply_file.write_text(msg + "\n", encoding="utf-8")

    # Export CHANGED flag for GitHub Actions output if available
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as fh:
            fh.write(f"changed={'true' if changed else 'false'}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
