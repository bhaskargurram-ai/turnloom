"""Write the thank-you comment for a merged pull request.

No model is involved: the text is fixed and only the contributor's login, the pull request and the repository
change. The title is the contributor's own text, so it appears only inside a code block, where nothing in it
can link, mention or render, and with its backticks replaced so it cannot close that block.
"""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import quote

MARKER = "<!-- turnloom-agent:thanks -->"
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")


def post(title, number, repository):
    """The LinkedIn post offered to the contributor, ready to edit."""
    title = " ".join(title.split()).replace("`", "'")
    if len(title) > 100:
        title = title[:100].rsplit(" ", 1)[0] + "..."
    return (f"My contribution to Turnloom was merged: \"{title}\"\n\n"
            "Turnloom is an open-source coding agent that keeps long sessions small and recoverable: "
            "it folds large tool results away and brings them back when the model asks.\n\n"
            f"The pull request: https://github.com/{repository}/pull/{number}\n"
            f"Have a look and give it a star: https://github.com/{repository}\n\n"
            "#opensource #python #AIagents #developertools")


def thanks(author, title, number, repository):
    """The comment: thanks by name, what happens next, and two ways to help that take a minute."""
    if not LOGIN.fullmatch(author):
        raise ValueError(f"not a GitHub login: {author!r}")
    pull = f"https://github.com/{repository}/pull/{number}"
    share = "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(pull, safe="")
    home = f"https://github.com/{repository}"
    return "\n\n".join([
        MARKER,
        f"Thank you, @{author}! Pull request #{number} is merged, and it goes out with the next release of Turnloom. "
        "Every fix like this one makes the agent better for everyone who uses it.",
        "If you'd like to help the project a little more, two things make a real difference to a small open-source project:",
        f"- **Star the repository** at [{repository}]({home}), so more people find it.\n"
        f"- **Share your contribution on LinkedIn.** [This link]({share}) opens a LinkedIn post with your pull request "
        "attached. LinkedIn does not let a link fill in the text, so here is a post you can copy, and change however "
        "you like:",
        "```text\n" + post(title, number, repository) + "\n```",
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
