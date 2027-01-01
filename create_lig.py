from pathlib import Path
from textwrap import dedent

import glyphs_codepoints
import glyphs_additionals

GLYPH_WIDTH  = 1150
STACK_DY    = 297

wordsTok = {
    f"{"".join(l + "' " for l in glyph)}": f"{glyph}Tok" for glyph in glyphs_codepoints.sp.values()
} | {
    f"{"".join(l + "' " for l in glyph)}": f"{glyph}Tok" for glyph in glyphs_additionals.sp + glyphs_additionals.sp_emmiters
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
    + [f"{glyph}Tok" for glyph in glyphs_additionals.sp_rendered
       if glyph not in glyphs_additionals.sp_ext_total + glyphs_additionals.sp_ext_low_total + glyphs_additionals.sp_ext_mid_total]
    + [ f"{glyph}StcTok" for glyph in glyphs_additionals.sp_scaled ]
    + [ f"{glyph}Tok" for glyph in glyphs_additionals.sp_outer ]
    + [ f"{glyph}OutTok" for glyph in glyphs_additionals.sp_outer ]
    + [ f"{glyph}InTok" for glyph in glyphs_additionals.sp_scaled ]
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

        {"\n        ".join(f"sub {"cartTally1Tok "*i}by cartTally{i}Tok;" for i in range(5, 1, -1))}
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

    @canComb = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_scaled)} ];
    @stacked = [ {" ".join(f"{glyph}StcTok" for glyph in glyphs_additionals.sp_scaled)} ];
    @canOut  = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_outer)} ];
    @outer   = [ {" ".join(f"{glyph}OutTok" for glyph in glyphs_additionals.sp_outer)} ];
    @inner   = [ {" ".join(f"{glyph}InTok" for glyph in glyphs_additionals.sp_scaled)} ];
    @joiners = [ stackJoinTok scaleJoinTok zwJoinTok ];
    {create_lookup(
        "joins",
        """
        sub @canComb hyphen' by stackJoinTok;
        sub hyphen' @canComb by stackJoinTok;

        sub @canComb plus' by scaleJoinTok;
        sub plus' @canComb by scaleJoinTok;

        sub @canComb ampersand' by zwJoinTok;
        sub ampersand' @canComb by zwJoinTok;
        """
    )}

    {create_lookup(
        "uniqComb",
        """
        sub aTok aTok aTok by aaaTok;
        sub aTok aTok by aaTok;

        sub oTok oTok oTok by oooTok;
        sub oTok oTok by ooTok;

        sub nTok nTok nTok by nnnTok;
        sub nTok nTok by nnTok;

        sub semeTok zwJoinTok aTok by semeaTok;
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

    {create_lookup(
        "preferredCombMethod",
        """
        sub @canOut  zwJoinTok' by scaleJoinTok;
        sub @canComb zwJoinTok' by stackJoinTok;
        """
    )}

    {create_lookup("stackedBottom", "sub @canComb' stackJoinTok by @stacked;")}
    {create_lookup("stackedTop", "sub stackJoinTok @canComb' by @stacked;")}
    {create_lookup("stackedBottomPos", f"pos @stacked' <0 {-STACK_DY} {GLYPH_WIDTH} 0> stackJoinTok;", apply=False)}
    {create_lookup("stackedTopPos", f"pos stackJoinTok @stacked' <{-GLYPH_WIDTH} {STACK_DY} 0 0>;", apply=False)}

    {create_lookup("combOuter", "sub @canOut' scaleJoinTok by @outer;")}
    {create_lookup("combInner", "sub scaleJoinTok @canComb' by @inner;")}
    markClass @inner <anchor 0 0> @INSIDE;
    {create_lookup(
        "combOuterAnch",
        """
        pos base akesiOutTok   <anchor  0   -76>  mark @INSIDE;
        pos base anpaOutTok    <anchor  0    223> mark @INSIDE;
        pos base anteOutTok    <anchor  0    0>   mark @INSIDE;
        pos base anuOutTok     <anchor  0    278> mark @INSIDE;
        pos base awenOutTok    <anchor  0   -278> mark @INSIDE;
        pos base ijoOutTok     <anchor  0    0>   mark @INSIDE;
        pos base ikeOutTok     <anchor  0   -168> mark @INSIDE;
        pos base insaOutTok    <anchor  0    223> mark @INSIDE;
        pos base janOutTok     <anchor  0    41>  mark @INSIDE;
        pos base joOutTok      <anchor -5   -103> mark @INSIDE;
        pos base kalaOutTok    <anchor  41   0>   mark @INSIDE;
        pos base kalamaOutTok  <anchor  0   -84>  mark @INSIDE;
        pos base kamaOutTok    <anchor  0   -278> mark @INSIDE;
        pos base kiliOutTok    <anchor  0   -55>  mark @INSIDE;
        pos base kiwenOutTok   <anchor  0    66>  mark @INSIDE;
        pos base konOutTok     <anchor  0    0>   mark @INSIDE;
        pos base lawaOutTok    <anchor -72   0>   mark @INSIDE;
        pos base lenOutTok     <anchor  0    109> mark @INSIDE;
        pos base lipuOutTok    <anchor  0    0>   mark @INSIDE;
        pos base lukaOutTok    <anchor  115 -91>  mark @INSIDE;
        pos base lukinOutTok   <anchor  0    0>   mark @INSIDE;
        pos base lupaOutTok    <anchor  0    278> mark @INSIDE;
        pos base majunaOutTok  <anchor  0   -148> mark @INSIDE;
        pos base mamaOutTok    <anchor  0    88>  mark @INSIDE;
        pos base maniOutTok    <anchor  0   -41>  mark @INSIDE;
        pos base miOutTok      <anchor  0    41>  mark @INSIDE;
        pos base mijeOutTok    <anchor  0    41>  mark @INSIDE;
        pos base monsiOutTok   <anchor  0    223> mark @INSIDE;
        pos base muOutTok      <anchor  0   -41>  mark @INSIDE;
        pos base musiOutTok    <anchor  0    0>   mark @INSIDE;
        pos base namakoOutTok  <anchor -11   94>  mark @INSIDE;
        pos base nanpaOutTok   <anchor  0    0>   mark @INSIDE;
        pos base nenaOutTok    <anchor  0   -278> mark @INSIDE;
        pos base niOutTok      <anchor  0    0>   mark @INSIDE;
        pos base nimiOutTok    <anchor  0    0>   mark @INSIDE;
        pos base olinOutTok    <anchor  0   -32>  mark @INSIDE;
        pos base onaOutTok     <anchor  41   0>   mark @INSIDE;
        pos base openOutTok    <anchor  0    278> mark @INSIDE;
        pos base palisaOutTok  <anchor  0    0>   mark @INSIDE;
        pos base panaOutTok    <anchor -11  -278> mark @INSIDE;
        pos base piOutTok      <anchor  75   75>  mark @INSIDE;
        pos base pilinOutTok   <anchor  0   -13>  mark @INSIDE;
        pos base pokaOutTok    <anchor -113  75>  mark @INSIDE;
        pos base pokiOutTok    <anchor  0    0>   mark @INSIDE;
        pos base ponaOutTok    <anchor  0    168> mark @INSIDE;
        pos base samaOutTok    <anchor  0    0>   mark @INSIDE;
        pos base seloOutTok    <anchor  0   -278> mark @INSIDE;
        pos base sewiOutTok    <anchor  0   -223> mark @INSIDE;
        pos base sijeloOutTok  <anchor  0   -278> mark @INSIDE;
        pos base sinOutTok     <anchor  0   -148> mark @INSIDE;
        pos base sinaOutTok    <anchor  0   -41>  mark @INSIDE;
        pos base sinpinOutTok  <anchor -223  0>   mark @INSIDE;
        pos base sitelenOutTok <anchor  0    84>  mark @INSIDE;
        pos base sokoOutTok    <anchor  0    53>  mark @INSIDE;
        pos base sonaOutTok    <anchor  0   -109> mark @INSIDE;
        pos base soweliOutTok  <anchor -49   128> mark @INSIDE;
        pos base suliOutTok    <anchor  0    278> mark @INSIDE;
        pos base sunoOutTok    <anchor  0    0>   mark @INSIDE;
        pos base tanOutTok     <anchor  41  -132> mark @INSIDE;
        pos base tawaOutTok    <anchor  0   -278> mark @INSIDE;
        pos base teloOutTok    <anchor  0    0>   mark @INSIDE;
        pos base tokiOutTok    <anchor  0   -46>  mark @INSIDE;
        pos base tomoOutTok    <anchor  0   -134> mark @INSIDE;
        pos base tonsiOutTok   <anchor  0    41>  mark @INSIDE;
        pos base tuOutTok      <anchor  0    0>   mark @INSIDE;
        pos base utaOutTok     <anchor  0    128> mark @INSIDE;
        pos base wawaOutTok    <anchor  0   -41>  mark @INSIDE;
        pos base wekaOutTok    <anchor  0    0>   mark @INSIDE;
        pos base wileOutTok    <anchor  0    44>  mark @INSIDE;
        pos base sotoOutTok    <anchor  112  0>   mark @INSIDE;
        pos base tejeOutTok    <anchor -112  0>   mark @INSIDE;

        pos base @canComb <anchor  0    0>   mark @INSIDE;
        """
        , apply=False
    )}
    {create_lookup("joinersCleanup", "sub scaleJoinTok by NULL;")}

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

    @extInput = [ parenLeft parenRight braceLeft braceRight ];
    {create_lookup(
        "exts",
        """
        ignore sub backslash @extInput';

        sub parenLeft'  by startExtTok;
        sub parenRight' by endExtTok;

        sub braceLeft'  by startExtLowTok;
        sub braceRight' by endExtLowTok;

        sub startRevExtTok' by startExtTok;
        sub endRevExtTok'   by endExtTok;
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
    @cartExclude = [ spaceTok combCartTok @tallyMarks @joiners ];
    {create_lookup(
        "cartScan",
        f"""
        ignore sub startCartTok' @lettersASCII combCartTok;

        ignore sub @cartState spaceTok' spaceTok';
        ignore sub @cartState endCartTok';

        sub startCartTok' by startCartTok .mark;

        {"\n        ".join(f"sub .mark period{i}' by cartDot{i}Tok combCartTok .mark;" for i in range(3, 0, -1))}
        sub @cartState colon' by cartColonTok combCartTok .mark;

        {"\n        ".join(f"sub .mark {"comma' "*i}by cartTally{i}Tok;" for i in range(5, 0, -1))}

        ignore sub @cartState @outer' @inner;
        ignore sub @cartState @stacked' stackJoinTok @stacked;

        sub @cartState @outer @inner' by @inner combCartTok .mark;
        sub @cartState @stacked stackJoinTok @stacked' by @stacked combCartTok .mark;

        sub @cartState @cartExclude' by @cartExclude .mark;

        sub @cartState @ANY' by @ANY combCartTok .mark;
        """
    )}
    {create_lookup("cartMarkCleanup", "sub .mark by NULL;")}

    @canExtBoth  = [ {" ".join(f"{glyph.removesuffix("Ext").removesuffix("B")}Tok" for glyph in glyphs_additionals.sp_ext_both)} ];
    @canExtRight = [ {" ".join(f"{glyph.removesuffix("Ext").removesuffix("R")}Tok" for glyph in glyphs_additionals.sp_ext_right)} ];
    @canExtLeft  = [ {" ".join(f"{glyph.removesuffix("Ext").removesuffix("L")}Tok" for glyph in glyphs_additionals.sp_ext_left)} ];
    @canExtMid   = [ {" ".join(f"{glyph.removesuffix("RExtMid")}Tok" for glyph in glyphs_additionals.sp_ext_mid_right)} ];

    @extBoth  = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_both)} ];
    @extRight = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_right)} ];
    @extLeft  = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_left)} ];

    @extLowBoth  = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_low_both)} ];
    @extLowRight = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_low_right)} ];
    @extLowLeft  = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_low_left)} ];

    @extMidRight = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_mid_right)} ];
    @extMidLeft  = [ {" ".join(f"{glyph}Tok" for glyph in glyphs_additionals.sp_ext_mid_left)} ];

    {create_lookup(
        "extGlyphs",
        """
        sub endExtTok    @canExtMid' startExtLowTok by @extMidRight;
        sub endExtLowTok @canExtMid' startExtTok    by @extMidLeft;

        sub endExtTok @canExtBoth' startExtTok by @extBoth;
        sub @canExtRight' startExtTok by @extRight;
        sub endExtTok @canExtLeft' by @extLeft;

        sub endExtLowTok @canExtBoth' startExtLowTok by @extLowBoth;
        sub @canExtRight' startExtLowTok by @extLowRight;
        sub endExtLowTok @canExtLeft' by @extLowLeft;
        """
    )}

    @extExclude = [ spaceTok combCartTok @tallyMarks combExtTok combPiExtTok startExtLowTok endExtLowTok @joiners ];
    {create_lookup(
        "extScan",
        """
        ignore sub .mark endExtTok';
        sub startExtTok' by startExtTok .mark;

        ignore sub .mark @outer' @inner;
        ignore sub .mark @stacked' stackJoinTok @stacked;

        sub .mark @outer @inner' by @inner combExtTok .mark;
        sub .mark @stacked stackJoinTok @stacked' by @stacked combExtTok .mark;

        sub .mark @extExclude' by @extExclude .mark;

        sub .mark @ANY' by @ANY combExtTok .mark;
        """
    )}
    {create_lookup("extMarkCleanup", "sub .mark by NULL;")}

    @extLowExclude = [ spaceTok startExtTok endExtTok combExtTok combPiExtTok combCartTok @tallyMarks @joiners ];
    @extLowANY = [ @ANY @extBoth @extRight @extLeft ];
    {create_lookup(
        "extLowScan",
        """
        ignore sub .mark endExtLowTok';
        sub startExtLowTok' by startExtLowTok .mark;

        ignore sub .mark @outer' @inner;
        ignore sub .mark @stacked' stackJoinTok @stacked;

        sub .mark @outer @inner' by @inner combExtLowTok .mark;
        sub .mark @stacked stackJoinTok @stacked' by @stacked combExtLowTok .mark;

        sub .mark @extLowExclude' by @extLowExclude .mark;

        sub .mark @extLowANY' by @extLowANY combExtLowTok .mark;
        """
    )}
    {create_lookup("extLowMarkCleanup", "sub .mark by NULL;")}

    {create_lookup(
        "extCart",
        """
        sub startCartTok combExtTok' by combExtCartTok;
        sub endCartTok   combExtTok' by combExtCartTok;

        sub startCartTok combExtLowTok' by combExtLowCartTok;
        sub endCartTok   combExtLowTok' by combExtLowCartTok;

        sub startCartTok combExtLowCartTok combExtTok' by combExtCartTok;
        sub endCartTok   combExtLowCartTok combExtTok' by combExtCartTok;
        """
    )}

    @alaExtRight = [ alaBExtTok alaRExtTok alaLExtMidTok ];
    @alaExtLeft  = [ alaBExtTok alaLExtTok alaRExtMidTok ];
    @alaExtRightLow = [ alaBExtLowTok alaRExtLowTok alaRExtMidTok ];
    @alaExtLeftLow  = [ alaBExtLowTok alaLExtLowTok alaLExtMidTok ];
    @extLines   = [ combExtTok combExtCartTok ];
    @extLinesAR = [ combExtARTok combExtARCartTok ];
    @extLinesAL = [ combExtALTok combExtALCartTok ];
    @extLinesLow   = [ combExtLowTok combExtLowCartTok ];
    @extLinesARLow = [ combExtARLowTok combExtARLowCartTok ];
    @extLinesALLow = [ combExtALLowTok combExtALLowCartTok ];
    {create_lookup(
        "extAla",
        """
        sub @alaExtRight @extLinesLow startExtTok @ANY @extLinesLow @extLines' by @extLinesAR;

        sub @alaExtRight    startExtTok    @ANY       @extLines'    by @extLinesAR;
        sub @alaExtRightLow startExtLowTok @extLowANY @extLinesLow' by @extLinesARLow;

        sub @extLines'    endExtTok    @alaExtLeft    by @extLinesAL;
        sub @extLinesLow' endExtLowTok @alaExtLeftLow by @extLinesALLow;
        """
    )}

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

    feature mark {{
        script DFLT;
            language dflt;
            lookup combOuterAnch;
        script latn;
            language dflt;
            lookup combOuterAnch;
    }} mark;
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
