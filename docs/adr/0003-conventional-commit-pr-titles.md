# PR titles follow Conventional Commits although the libraries do not

The Ballerina libraries do not use Conventional Commits today, but the skills write PR titles as `type(scope): subject`. Libraries squash and merge, and the squash commit takes the PR title, so the title is the commit message. If the user asks to override it, the skill warns once that a good reason is needed and asks them to confirm; it does not ask for the reason.
