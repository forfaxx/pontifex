#!/usr/bin/env python3
"""
pontifex.py 🃏 - Neal Stephenson’s “Solitaire” aka Pontifex cipher from *Cryptonomicon*

Usage:
    echo "HELLO WORLD" | ./pontifex.py --key "CRYPTONOMICON"
    ./pontifex.py --key "FOO" ENCODED_TEXT_HERE
    ./pontifex.py --decode --key "FOO" ENCODED_TEXT
    ./pontifex.py --group "HELLO WORLD"
    ./pontifex.py                   # Interactive mode

Notes:
    - Only uppercase A–Z characters are encoded; others are stripped.
    - Use --decode to reverse the cipher (same key must be used).
    - Keystream is symmetric: encoding and decoding use the same algorithm.

────────────────────────────────────────────────────────────────

📖 Historical Perl version (for fun/historical context)

Developed *in-universe* by Bruce Schneier for *Cryptonomicon*. Appears around page 594
(as a cipher listing) — this is the “Pontifex” Perl script; preserved here as a curiosity only.

    #!/usr/bin/perl
    $_=pop;@_=split//,"A".."Z";s/[^A-Z]//g;y/A-Z/01-26/;@x=split//;
    @d=(1..52,"A","B");sub K{for($i=0;$i<@d;++$i){$d[$i]=54 if$d[$i]eq"B";
    $d[$i]=53 if$d[$i]eq"A"}$i=index("@d",53);splice(@d,$i,1);splice(@d,
    ($i+1)%54,0,53);$i=index("@d",54);splice(@d,$i,1);splice(@d,($i+2)%54,
    0,54);($a,$b)=sort{index("@d",$a)<=>index("@d",$b)}(53,54);@d=(@d[$b+1..
    $#d],@d[$a..$b],@d[0..$a-1]);$c=$d[53];$c=53 if$c==54;@d=(@d[$c..52],
    @d[0..$c-1],$d[53]);$c=$d[$d[0]];redo if$c==53||$c==54;$c}

────────────────────────────────────────────────────────────────
"""

import sys
import argparse
import string

JOKER_A = 53
JOKER_B = 54

# --------------------------
# Utilities
# --------------------------

def letter_to_number(c: str) -> int:
    """Convert a single uppercase letter (A-Z) to a number 1-26."""
    return ord(c) - ord('A') + 1

def number_to_letter(n: int) -> str:
    """Convert a number 1-26 to an uppercase letter (A-Z)."""
    return chr((n - 1) % 26 + ord('A'))

def clean_message(msg: str) -> str:
    """Return uppercase A-Z characters from the message, stripping out others."""
    return ''.join(c for c in msg.upper() if c in string.ascii_uppercase)

# --------------------------
# Deck operations
# --------------------------

def init_deck():
    """Return a new ordered Pontifex deck: cards 1-52 plus Jokers 53 and 54."""
    return list(range(1, 55))

def move_joker(deck, joker, positions=1):
    """Move a joker forward by a specified number of positions in the deck (wrapping)."""
    for _ in range(positions):
        idx = deck.index(joker)
        deck.pop(idx)
        deck.insert((idx + 1) % len(deck), joker)

def triple_cut(deck):
    """Perform a triple cut of the deck around the two jokers."""
    a, b = sorted([deck.index(JOKER_A), deck.index(JOKER_B)])
    deck[:] = deck[b+1:] + deck[a:b+1] + deck[:a]

def count_cut(deck, value=None):
    """
    Perform a count cut using the value provided (or the bottom card).
    Moves the top N cards just above the last card.
    Spec rule: if bottom is 54, treat as 53.
    """
    if value is None:
        value = deck[-1]
    if value == JOKER_B:  # treat 54 as 53
        value = JOKER_A
    if value >= len(deck):  # safety (should not trigger now)
        return
    cut = deck[:value]
    deck[:] = deck[value:-1] + cut + [deck[-1]]

def one_round(deck):
    """
    One Solitaire round (no output):
      1) Move A joker down 1
      2) Move B joker down 2
      3) Triple cut
      4) Count cut by bottom card (54 counts as 53)
    """
    move_joker(deck, JOKER_A, 1)
    move_joker(deck, JOKER_B, 2)
    triple_cut(deck)
    count_cut(deck)

def apply_key(deck, key):
    """
    Key schedule per Schneier:
      For each A–Z in the key:
        - do one_round()
        - then an extra count cut by the letter value (A=1..Z=26)
      (No output produced during keying.)
    """
    for ch in clean_message(key):
        one_round(deck)
        count_cut(deck, letter_to_number(ch))

def keystream_value(deck) -> int:
    """
    Produce the next keystream value (1–26), skipping jokers.
    Output step:
      - Look at top card value T (treat 54 as 54 here; spec uses raw top value)
      - Let V = deck[T] (if T==54, Python indexing wraps anyway, but spec-wise T=54 is valid)
      - If V is a joker, repeat the whole round
      - Otherwise map V: if V > 26, subtract 26 → return 1..26
    """
    while True:
        one_round(deck)

        top = deck[0]
        # In the spec, when using the top card to count, 54 is used as 54 (not 53)
        idx = top if top < len(deck) else JOKER_A  # defensive; 54 < 54 is False, but top will be 1..54
        val = deck[idx % len(deck)]  # safe wrap

        if val in (JOKER_A, JOKER_B):
            continue

        # Map 27..52 → 1..26
        if val > 26:
            val -= 26
        return val

def generate_keystream(deck, length):
    """Generate a list of keystream values (1-26), one for each letter in the message."""
    return [keystream_value(deck) for _ in range(length)]

# --------------------------
# High-level transform
# --------------------------

def group_output(text, size=5):
    """Group output text into blocks of N letters (default 5)."""
    return ' '.join(text[i:i+size] for i in range(0, len(text), size))

def transform(text, key, decrypt=False, group=False):
    """
    Encode or decode text using the Pontifex/Solitaire cipher.

    Args:
        text (str): Message to encode or decode.
        key (str): Cipher key.
        decrypt (bool): True to decode; False to encode.
        group (bool): True to group output in blocks.

    Returns:
        str: Transformed (ciphertext or plaintext) string.
    """
    clean = clean_message(text)
    if not clean:
        return ""

    deck = init_deck()
    if key:
        apply_key(deck, key)

    stream = generate_keystream(deck, len(clean))
    out = []

    for t, s in zip(clean, stream): # t = text letter, s = keystream value
        t_val = letter_to_number(t) # Convert letter to number (1-26)
        if decrypt: # If decrypting, reverse the keystream operation
            num = (t_val - s - 1) % 26 + 1 # Wrap around 1-26
        else:
            num = (t_val + s - 1) % 26 + 1 # Wrap around 1-26
        out.append(number_to_letter(num)) # Convert back to letter

    result = ''.join(out)
    return group_output(result) if group else result

# --------------------------
# CLI
# --------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Solitaire cipher from *Cryptonomicon*. Encode/decode uppercase A–Z only. Use --decode to decode. Use --group for 5-letter blocks.",
        epilog="""
Examples:
  echo 'HELLO WORLD' | ./pontifex.py --key 'CRYPTONOMICON'
  ./pontifex.py --key 'FOO' ENCODED_TEXT
  ./pontifex.py --decode --key 'FOO' ENCODED_TEXT
  ./pontifex.py --group 'HELLO WORLD'
  ./pontifex.py   # Interactive mode
"""
    )
    parser.add_argument("text", nargs="*", help="Text to encode (A–Z only)")
    parser.add_argument("--key", "-k", help="Key to seed the deck", default="")
    parser.add_argument("--decode", "-d", action="store_true", help="Decode instead of encode")
    parser.add_argument("--group", "-g", action="store_true", help="Group output in 5-letter blocks")
    args = parser.parse_args()

    if args.text:
        input_text = ' '.join(args.text)
        print(transform(input_text, args.key, decrypt=args.decode, group=args.group))

    elif not sys.stdin.isatty():
        for line in sys.stdin:
            out = transform(line, args.key, decrypt=args.decode, group=args.group)
            if out:
                print(out)

    else:
        print("pontifex/solitaire.py 🃏 - enter text to transform, Ctrl-D to exit:")
        try:
            while True:
                line = input() # Read a line from stdin
                result = transform(line, args.key, decrypt=args.decode, group=args.group) # Transform the input line
                if result: # Only print if result is not empty
                    print(result) # Print the transformed result
        except (EOFError, KeyboardInterrupt): # Handle Ctrl-D or Ctrl-C to exit
            print()
            sys.exit(0) # Exit gracefully
