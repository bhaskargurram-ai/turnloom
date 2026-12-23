"""Write the thank-you comment for a merged pull request.

No model is involved: the text is fixed and only the contributor's login, the pull request and the repository
change. The LinkedIn post itself is written by the share page in docs/share/, which reads the pull request from
GitHub, so the contributor's title never reaches this comment.
"""

import argparse
import re
import sys
from pathlib import Path

MARKER = "<!-- turnloom-agent:thanks -->"
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")


def share_page(repository, number):
    """The page that opens the phone's share sheet, or LinkedIn's share page on a computer, with the post filled in."""
    owner, name = repository.split("/", 1)
    return f"https://{owner.lower()}.github.io/{name}/share/?pr={number}"


def thanks(author, title, number, repository):
    """The comment: thanks by name, what happens next, and two ways to help that take a minute."""
    if not LOGIN.fullmatch(author):
        raise ValueError(f"not a GitHub login: {author!r}")
    home = f"https://github.com/{repository}"
    return "\n\n".join([
        MARKER,
        f"Thank you, @{author}! Pull request #{number} is merged, and it goes out with the next release of Turnloom. "
        "Every fix like this one makes the agent better for everyone who uses it.",
        "If you'd like to help the project a little more, two things make a real difference to a small open-source project:",
        f"- **Star the repository** at [{repository}]({home}), so more people find it.\n"
        f"- **Share your contribution on LinkedIn.** [This page]({share_page(repository, number)}) has a post about "
        "your pull request ready to go. On a phone it opens your share menu: pick LinkedIn and the post is filled in. On a computer "
        "it copies the post and opens LinkedIn for you to paste it.",
        f"And if you want another thing to work on, the [good first issues]({home}/labels/good%20first%20issue) "
        "are a good place to look. We'd be glad to see you again.",
        "---",
        f"<sub>Sent by [Turnloom](https://github.com/{repository})'s automation when a pull request is merged.</sub>",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--author", required=True, help="The pull request author's login")
    parser.add_argument("--title", default="", help="The pull request's title")
    parser.add_argument("--number", type=int, required=True)
    parser.add_argument("--repository", required=True, help="owner/name")
    parser.add_argument("--out", type=Path, required=True, help="Where to write the comment")
    args = parser.parse_args()
    try:
        text = thanks(args.author, args.title, args.number, args.repository)
    except ValueError as error:
        print(f"::error::No thank-you was written: {error}")
        return 1
    args.out.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
