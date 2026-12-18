# clip-token

Pass a file path to a program that needs a token. The token stays out of
the command line and terminal output.

## Contents

- [Install](#install)
- [Use](#use)
- [Test](#test)

## Install

Use Python 3.9 or later at `/usr/bin/python3`. Linux requires a Wayland
session and [wl-paste](https://github.com/bugaevc/wl-clipboard).
On macOS the script uses the built-in `pbpaste`.

From this directory, choose a directory on your PATH and install the script.
The following example uses `~/.local/bin` and replaces any existing copy there.

```sh
mkdir -p "$HOME/.local/bin"
install -m 700 clip-token "$HOME/.local/bin/clip-token"
```

## Use

Copy a single token, then run `clip-token` without arguments. On success
it prints only the absolute path. To capture that path in a shell variable:

```sh
token_file=$(clip-token)
```

After a successful run, pass the quoted path `"$token_file"` to a program
that reads a token from a file. Delete it when finished:

```sh
rm -- "$token_file"
```

Each invocation creates a separate plaintext file under
`~/.local/state/clip-token` with mode `0600`. The directory must belong to
you and deny group and other access. Files persist until you delete them,
even if the script cannot print the path. The clipboard and its history
are not cleared.

Tokens must contain 1 to 16,384 printable ASCII bytes without spaces.
One trailing LF, CR, or CRLF is stripped. Clipboard reads time out after
five seconds.

## Test

Run `python3 -m unittest -v test_clip_token` from this directory.
Tests use temporary home directories and simulated clipboard commands.
