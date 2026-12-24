from pathlib import Path
from textwrap import dedent

import glyphs_codepoints
import glyphs_additionals

GLYPH_WIDTH = 1150
STACK_DY    = 297

wordsTok = {
    f"{"".join(l + "' " for l in glyph)}": f"{glyph}Tok" for glyph in glyphs_codepoints.sp.values()
} | {
    f"{"".join(l + "' " for l in glyph)}": f"{glyph}Tok" for glyph in glyphs_additionals.sp + glyphs_additionals.sp_uniq_vars
}

lowerASCII = [glyph for glyph in glyphs_codepoints.ASCII_lower.values()]
upperASCII = [glyph for glyph in glyphs_codepoints.ASCII_upper.values()]

lookups = []

def trim(s):
    s = s.lstrip("\n")
    s = s.lstrip(" ")

    s = s.rstrip("\n")
    s = s.rstrip(" ")
    s = s.rstrip("\n")

    return s

def create_lookup(name, body, apply=True):
    if apply:
        lookups.append(name)

    return f"lookup {name} {{\n        lookupflag 0;\n        {trim(body)}\n    }} {name};\n"

def create_words_lookup(glyphs, length):
    name = f"tpWordsLig{length}"
    letters = " ".join(["@lettersTok'"] * length)
    
    ligs = ""
    for seq, glyph in glyphs.items():
        ligs += f"\n        sub {seq}by {glyph};"

    lookup = create_lookup(
        name,
        f"""
        ignore sub backslash {letters};

        ignore sub @lettersBlock {letters};
        ignore sub {letters} @lettersBlock;
        {ligs}
        """
    )
    return lookup

allWordsTok = (
      [f"{glyph}Tok" for glyph in glyphs_codepoints.sp.values()]
    + [f"{glyph}Tok" for glyph in glyphs_codepoints.sp_vars.values()]
)
#    @wordsTok = [ {" ".join(allWordsTok)} ];

anyGlyphs = (
    [s for s in glyphs_codepoints.ASCII.values()]
    + [f"{glyph}Tok" for glyph in glyphs_codepoints.sp_rendered.values()]
    + [f"{glyph}Tok" for glyph in glyphs_additionals.sp_rendered]
    + ["longTok", "space", "spaceTok", "fullSpaceTok"]
)

ligatures = dedent(f"""\
    @lowerASCII = [ {" ".join(glyph for glyph in lowerASCII)} ];
    @upperASCII = [ {" ".join(glyph for glyph in upperASCII)} ];
    @lettersASCII = [ @lowerASCII @upperASCII ];
    @lettersTok = [ a e i o u j k l m n p s t w ];
    @tallyMarks = [ {" ".join(f"cartTally{i}Tok" for i in range(1, 6))} ];
    @lettersBlock = [ {" ".join(l for l in lowerASCII + upperASCII if l != "V")} ];

    @ANY = [ {" ".join(anyGlyphs)} ];

    languagesystem DFLT dflt;
    languagesystem latn dflt;

    @spaces = [ space tilde bar ];
    {create_lookup(
        "spaces",
        """
        ignore sub backslash @spaces';

        sub space' by spaceTok;
        sub tilde' by space;
        sub bar'   by fullSpaceTok;
        """
    )}

    {create_lookup(
        "periods",
        "\n        ".join(f"sub {"period1 "*i}by period{i};" for i in range(3, 1, -1))
    )}

    {create_lookup(
        "nasinSitelenKalama",
        f"""
        {"\n        ".join(f"sub {"cartDot1Tok "*i}by cartDot{i}Tok;" for i in range(3, 1, -1))}

        {"\n        ".join(f"sub .mark {"cartTally1Tok "*i}by cartTally{i}Tok;" for i in range(5, 0, -1))}
        """
    )}

    {"\n    ".join(create_words_lookup({
        seq: glyph
        for seq, glyph in wordsTok.items()
        if seq.count("'") == length
        }, length
    ) for length in sorted(set(seq.count("'") for seq in wordsTok)))}

    @wordsAlt = [ {" ".join(f"{glyph[:-1]}Tok" for glyph in glyphs_codepoints.sp_vars.values())
                  } {" ".join(f"{glyph[:-1]}Tok" for glyph in glyphs_additionals.sp_vars)} ];
    {create_lookup("alt", "sub @wordsAlt two' by altTok;")}
    {create_lookup(
        "dirs",
        """
        sub niTok V' less' by dirSWTok;
        sub niTok less' V' by dirSWTok;

        sub niTok circum' less' by dirNWTok;
        sub niTok less' circum' by dirNWTok;

        sub niTok circum' greater' by dirNETok;
        sub niTok greater' circum' by dirNETok;

        sub niTok V' greater' by dirSETok;
        sub niTok greater' V' by dirSETok;
        
        sub niTok V'       by dirSTok;
        sub niTok less'    by dirWTok;
        sub niTok circum'  by dirNTok;
        sub niTok greater' by dirETok;
        """
    )}

    {create_lookup(
        "vars",
        f"""
        {"\n        ".join(f"sub {glyph[:-1]}Tok altTok by {glyph}Tok;" for glyph in glyphs_codepoints.sp_vars.values())}
        {"\n        ".join(f"sub {glyph[:-1]}Tok altTok by {glyph}Tok;" for glyph in glyphs_additionals.sp_vars)}

        sub niTok dirSTok  by niSTok;
        sub niTok dirSWTok by niSWTok;
        sub niTok dirWTok  by niWTok;
        sub niTok dirNWTok by niNWTok;
        sub niTok dirNTok  by niNTok;
        sub niTok dirNETok by niNETok;
        sub niTok dirETok  by niETok;
        sub niTok dirSETok by niSETok;
        """
    )}

    {create_lookup(
        "long",
        """
        ignore sub backslash underscore';

        sub underscore' by longTok;
        """
    )}
    {create_lookup(
        "longGlyphs1",
        "\n        ".join(f"sub {glyph.replace("Long", "")}Tok longTok by {glyph}Tok;" for glyph in glyphs_additionals.sp_long)
    )}
    {create_lookup(
        "longGlyphs2",
        "\n        ".join(f"sub {glyph}Tok by {glyph}Tok longTok;" for glyph in glyphs_additionals.sp_long)
    )}

    @joiners = [ hyphen plus ampersand ];
    {create_lookup(
        "joins",
        """
        ignore sub backslash @joiners';

        sub hyphen'    by stackJoinTok;
        sub plus'      by scaleJoinTok;
        sub ampersand' by zwJoinTok;
        """
    )}

    @canStack = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_scaled)} ];
    @scaled = [ {" ".join(f"{glyph}SclTok" for glyph in glyphs_additionals.sp_scaled)} ];

    {create_lookup("stackedBottom", "sub @canStack' stackJoinTok by @scaled;")}
    {create_lookup("stackedTop", "sub stackJoinTok @canStack' by @scaled;")}
    {create_lookup("stackedBottomPos", f"pos @scaled' <0 {-STACK_DY} 0 0> stackJoinTok;", apply=False)}
    {create_lookup("stackedTopPos", f"pos stackJoinTok @scaled' <{-GLYPH_WIDTH} {STACK_DY} {-GLYPH_WIDTH} 0>;", apply=False)}

    @cartInput = [ bracketLeft equal bracketRight ];
    @cartContour = [ startCartTok combCartTok endCartTok];
    {create_lookup(
        "cartouche",
        """
        ignore sub backslash @cartInput';

        sub bracketLeft' by startCartTok;
        sub bracketRight' by endCartTok;
        sub equal' by combCartTok;
        """
    )}

    @latCont = [ @lettersASCII endCartTok ];
    {create_lookup(
        "latCartScan",
        """
        sub combCartTok .mark @lettersASCII' @latCont by @lettersASCII combCartTok .mark;
        sub combCartTok .mark @lettersASCII' by @lettersASCII combCartTok .mark endCartTok;

        ignore sub @lettersASCII @upperASCII';
        ignore sub startCartTok @upperASCII';
        ignore sub combCartTok @upperASCII';
        ignore sub combCartTok spaceTok @upperASCII';
        ignore sub combCartTok .mark @upperASCII';

        ignore sub backslash @upperASCII';

        sub @upperASCII' @latCont by startCartTok @upperASCII combCartTok .mark;
        sub @upperASCII' by startCartTok @upperASCII combCartTok .mark endCartTok;
        """
    )}
    {create_lookup("latCartMarkCleanup", "sub .mark by NULL;")}

    {create_lookup(
        "backslashCleanup",
        """
        sub backslash' backslash' by backslash;
        sub backslash' by NULL;
        """
    )}

    @cartState = [ .mark @tallyMarks ];
    {create_lookup(
        "cartScan",
        f"""
        ignore sub startCartTok' @lettersASCII combCartTok;

        ignore sub @cartState spaceTok' spaceTok';
        ignore sub @cartState endCartTok';

        sub startCartTok' by startCartTok .mark;

        sub @cartState spaceTok' by spaceTok .mark;

        {"\n        ".join(f"sub .mark period{i}' by cartDot{i}Tok combCartTok .mark;" for i in range(3, 0, -1))}
        sub @cartState colon' by cartColonTok combCartTok .mark;

        {"\n        ".join(f"sub .mark {"comma' "*i}by cartTally{i}Tok;" for i in range(5, 0, -1))}

        sub .mark @tallyMarks' by @tallyMarks;

        sub @cartState @ANY' by @ANY combCartTok .mark;
        """
    )}

    {create_lookup("cartMarkCleanup", "sub .mark by NULL;")}


    feature liga {{
        script DFLT;
            language dflt;
            {"\n            ".join([f"lookup {lookup};" for lookup in lookups])}
        script latn;
            language dflt;
            {"\n            ".join([f"lookup {lookup};" for lookup in lookups])}
    }} liga;

    feature kern {{
        script DFLT;
            language dflt;
            lookup stackedBottomPos;
            lookup stackedTopPos;
        script latn;
            language dflt;
            lookup stackedBottomPos;
            lookup stackedTopPos;
    }} kern;
""")

# sad, but this breaks with a line break
# just want to leave this here
#    {create_lookup(
#        "quoteScan",
#        """
#        sub .mark quotedbl' by toTok;
#        sub quotedbl' by teTok .mark;
#        sub .mark @ANY' by @ANY .mark;
#        """
#    )}
#
#    {create_lookup("quoteMarkCleanup", "sub .mark by NULL;")}

def create_ligatures():
    Path("ligatures.fea").write_text(ligatures, encoding="utf-8")

if __name__ == "__main__":
    create_ligatures()
