# nasin-linja
[Russian](README_RU.MD)
---

![preview](preview.png)

A font for **sitelen pona**. Latin-script text is turned into sitelen pona glyphs: just swap the font - every substitution is done by the font itself. Like [sitelen sa](https://jackhumbert.github.io/sitelen-sa/), it matches whole words, not just letter sequences.

The input differs in places from sitelen pona [ASCII-input](https://sitelenpona.net/ascii.html).

## Escaping

Most automatic substitutions can be cancelled by putting a `\` (backslash) before a character or before the start of a word. `\\` renders as a single `\`.

| input | result |
|---|---|
| `\toki` | letters instead of a glyph |
| `\[` | a bracket without opening a cartouche |
| `\(` | a parenthesis without opening an extended glyph |
| `\{` | a brace without opening a low extended glyph |
| `\A` | a letter without a cartouche |
| `\_` | a plain underscore |
| `\=` | a plain equals sign |
| `\\` | one visible backslash |
| `\\ toki` | a backslash and a glyph |

## Spaces

| input | result |
|---|---|
| ` ` (regular space) | zero width |
| `~` | half a glyph width |
| `\|` | a full glyph width |

## Words

A word written in Latin script is replaced with a glyph, but only on an exact match with an existing word.

### Differences from the usual set

| what | how |
|---|---|
| `sewi` | the alternative glyph by default (an upside-down `anpa`); the standard one is `sewi2` |
| `ni` | has no direction on its own, a direction must be added separately |
| `pu` | not present |

## Alternative glyphs

| input | glyph |
|---|---|
| `mu2` | alternative `mu` |
| `mute2` | alternative `mute` |
| `sewi2` | standard `sewi` |

## Combined glyphs

The following characters are used to combine glyphs:

| input | method |
|---|---|
| `+` | nested combinations |
| `-` | one glyph above another |
| `&` | automatic choice or unique combinations (only `seme&a` for now) |

Not every glyph renders correctly in nested combinations. `&` picks the nested combination on its own when the inner glyph won't overlap the outer glyph's outline; otherwise it stacks them.

| input | result |
|---|---|
| `tomo+pona` | `tomo` outside, `pona` inside |
| `tomo-pona` | `tomo` below, `pona` above |
| `tomo&pona` | automatically chooses the nested combination |
| `nasin+ike` | `nasin` outside, `ike` inside; `ike` overlaps the outline of `nasin` |
| `nasin-ike` | `nasin` below, `ike` above |
| `nasin&ike` | automatically chooses the stacked combination |

### Unique combinations

| input | glyph |
|---|---|
| `aa` / `aaa` | `a` with extra emitters |
| `oo` / `ooo` | `o` with extra emitters |
| `nn` / `nnn` | `n` with extra emitters |
| `seme&a` | unique `seme` + `a` combination |

Glyphs with extra emitters are typed without any extra characters.

## Long `a` and `n`

| input | result |
|---|---|
| `a_` | long `a` |
| `aa_` | long `aa` |
| `aaa_` | long `aaa` |
| `n_` | long `n` |
| `nn_` | long `nn` |
| `nnn_` | long `nnn` |
| `a__`, `a___` | each additional `_` lengthens the stroke |

## Directional `ni`

| input | direction |
|---|---|
| `ni` | no direction |
| `niV` | down |
| `ni<` | left |
| `ni^` | up |
| `ni>` | right |
| `niV<` / `ni<V` | down-left |
| `ni^<` / `ni<^` | up-left |
| `ni^>` / `ni>^` | up-right |
| `niV>` / `ni>V` | down-right |

Unlike *ASCII-input*, `V` must be uppercase (a limitation of the way Latin script are turned into glyphs. On the other hand, all the other direction markers need `shift` anyway).

## Cartouches

| input | result |
|---|---|
| `[` | start of a cartouche |
| `]` | end of a cartouche |
| `=` | middle of a cartouche |
| `[toki pona]` | a cartouche with content |

A cartouche can hold anything: glyphs (including combined ones), Latin letters, digits, punctuation.

### Latin cartouches

Words that starts with a capital letter are automatically placed in a cartouche.

| input | result |
|---|---|
| `Nalin` | cartouche "Nalin" |
| `Lalala` | cartouche "Lalala" |
| `A B` | two separate cartouches |
| `aA` | no cartouche opens |
| `\A` | a plain letter without a cartouche |

### [nasin sitelen kalama](https://sona.pona.la/wiki/nasin_sitelen_kalama)

| input | result |
|---|---|
| `.` | one dot |
| `..` | two dots |
| `...` | three dots |
| `:` | colon |

Outside cartouches, dots and colons are ordinary punctuation.

### [nasin sitelen kalama pi linja lili](https://sona.pona.la/wiki/nasin_sitelen_kalama_pi_linja_lili)

| input | result |
|---|---|
| `,` | one tally mark |
| `,,` | two |
| `,,,` | three |
| `,,,,` | four |
| `,,,,,` | five |

Outside a cartouche, commas stay commas.

## Extended glyphs

Some glyphs can have an [extended](https://sona.pona.la/wiki/Extended_glyphs) (long) version. There is also a *low* version of extended glyphs, which lets you nest them or use them together with cartouches.

![extended preview](extended_preview.png)

| input | result |
|---|---|
| `(` | start of an extended glyph |
| `)` | end of an extended glyph |
| `{` | start of a low extended glyph |
| `}` | end of a low extended glyph |
| `tawa(mi)` | extended `tawa` and underlined `mi` |
| `toki tawa{jan pi(ma pona)}` | low extended `tawa` and a nested `pi` |
| `(tenpo ni)la` | underline under `tenpo ni` and `la` extended to the left |
| `{tawa(mi)}la` | `la` with a low extension to the left and a nested `tawa` |
| `(ijo)ala(ijo)` | underlines under `ijo` and `ala` extended on both sides |
| `tawa(ijo)kama` | underline under `ijo`; both `tawa` and `kama` are joined to the underline |

Glyphs that can extend to the right: `ala`, `alasa`, `anu`, `awen`, `kama`, `ken`, `kepeken`, `lon`, `nanpa`, `open`, `pi`, `pini`, `sama`, `sona`, `tan`, `tawa`, `wile`.

Glyphs that can extend to the left: `ala`, `anu`, `awen`, `kama`, `la`, `sama`.

Glyphs that can extend on both sides: `ala`, `anu`, `awen`, `sama`.

Glyphs that extend on both sides have a form where the extension is low on one side and regular on the other (except `sama`).

## Punctuation

| input | result |
|---|---|
| `.` | period |
| `..` | two periods in one glyph |
| `...` | three periods in one glyph |
| `te` / `to` | quotation marks |

## Known limitations

Some graphics editors (and possibly other software) can't correctly handle the substitutions used for cartouches and extended glyphs, due to the way they process text. This has been observed in ibis and kleki: the cartouche outline and the underline of extended glyphs don't stretch past a single character. Unfortunately, there is nothing I can do to fix it.

## Building

Developed with `Python 3.14.8`.

```
python -m pip install -r requirements.txt
python main.py
```

## License

Licensed under the [SIL Open Font License 1.1](OFL.txt)