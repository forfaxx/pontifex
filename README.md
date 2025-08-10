# 🃏 Pontifex (Solitaire) Cipher

An implementation of Neal Stephenson’s “Pontifex” cipher (also called the *Solitaire* cipher)  
from *Cryptonomicon*, designed *in-universe* by Bruce Schneier.

This script encodes and decodes uppercase A–Z text using a simulated deck of playing cards  
(including two jokers) to generate a symmetric keystream.  
It’s pure Python 3, self-contained, and includes a historical Easter egg — the original  
Perl snippet from the novel.

---

## 📖 Background

The **Pontifex** cipher is a stream cipher you can run entirely by hand with an ordinary deck of 54 cards.  
In *Cryptonomicon*, it’s presented as a secure way to communicate under wartime conditions when  
no specialized equipment is available.

Real-world cryptographer Bruce Schneier actually designed the algorithm for the book,  
and later published the full spec. The rules boil down to:

1. Shuffle / key the deck.
2. Repeat:
   - Move Joker A down 1.
   - Move Joker B down 2.
   - Triple cut.
   - Count cut using bottom card.
   - Output card N from top as keystream value (map 27–52 → 1–26).
   - Skip output if it’s a joker.

The keystream is used to shift letters forward or backward in the alphabet.

---

## 🚀 Features

- Encode **and** decode text with the same algorithm (`--decode` flag reverses it).
- Optional **5-letter grouping** for classic cipher look.
- Strips all non-A–Z characters automatically.
- Deterministic output — same key + same message = same result.
- Pure Python 3, no dependencies.
- Includes Schneier’s original **Perl one-liner** for historical flavor.

---

## 🛠 Usage

```bash
# Encode text
echo "HELLO WORLD" | ./pontifex.py --key "CRYPTONOMICON"

# Decode text
./pontifex.py --decode --key "CRYPTONOMICON" "ENCODED_TEXT"

# Group output into 5-letter blocks
./pontifex.py --group "HELLO WORLD" --key "FOO"

# Interactive mode
./pontifex.py
```

| Flag           | Description                                             |
|----------------|---------------------------------------------------------|
| `--key`, `-k`  | Cipher key (string)                                     |
| `--decode`, `-d` | Decode instead of encode                               |
| `--group`, `-g` | Group output in 5-letter blocks                         |
| `text`         | Message to encode/decode (reads from stdin if omitted)  |


## Example
```bash
$ echo "HELLO WORLD" | ./pontifex.py --key "CRYPTONOMICON" --group
ITHZU JIWGR

$ echo "ITHZU JIWGR" | ./pontifex.py --decode --key "CRYPTONOMICON"
HELLOWORLD
```


## Installation 

Clone the repo and make it executable: 

```bash
git clone https://github.com/YOURNAME/pontifex-cipher.git
cd pontifex-cipher
chmod +x pontifex.py
```

Run directly: 

```bash
./pontifex.py --key "SECRET" "YOURMESSAGE"
```

Or via Python: 

```bash
python3 pontifex.py --key "SECRET" "YOURMESSAGE"
```



## References

- [*Cryptonomicon*](https://en.wikipedia.org/wiki/Cryptonomicon) — [Neal Stephenson](https://en.wikipedia.org/wiki/Neal_Stephenson)

- [“The Solitaire Encryption Algorithm”](https://www.schneier.com/academic/solitaire/) — [Bruce Schneier](https://en.wikipedia.org/wiki/Bruce_Schneier)

- Schneier’s original Perl implementation (as printed in the novel)


## ⚠ Disclaimer 

This cipher is not secure by modern cryptographic standards.
It’s a fun, educational tool and a neat piece of fictional-turned-real crypto history.

## License

[MIT LICENSE](LICENSE)


## Conclusion 

Check out my in-depth post on [Adminjitsu](https://adminjitsu.com/posts/pontifex/)