# Facebook captions (from Vayechi 5787, Chris approved): one post a day with the EN + AF cards together,
# both hooks in plain text (no Unicode bold: screen readers spell it out and Facebook search can't find it), the 5th question in both
# languages with a call to answer in the comments, and the teaser. The link goes in the first comment,
# never in the post. Usage: python3 -I tools/weekly/fb.py WEEK.json OUTDIR
import json, os, sys, unicodedata
w = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
SITE = "https://thewayderech.co.za/aliyah-a-day"
def bold(s):
    def word(t):
        if any(ord(ch) > 127 and not ch.isspace() for ch in t if ch.isalpha()): return t
        r = ""
        for ch in t:
            if "A" <= ch <= "Z": r += chr(0x1D5D4 + ord(ch) - 65)
            elif "a" <= ch <= "z": r += chr(0x1D5EE + ord(ch) - 97)
            elif "0" <= ch <= "9": r += chr(0x1D7EC + ord(ch) - 48)
            else: r += ch
        return r
    return " ".join(word(t) for t in s.split(" "))
res = []
for a in w:
    e, f = a["en"], a["af"]
    k = a.get('lead', 4)
    cap = "\n\n".join([
        e["hook"], f["hook"],
        f"Today’s question: {e['questions'][k]['q']}\nVandag se vraag: {f['questions'][k]['q']}\nAnswer in the comments. / Antwoord in die kommentaar.",
        e["teaser"].rstrip(":") + ".\n" + f["teaser"].rstrip(":") + ".",
        "Today’s Aliyah: link in the first comment.\nVandag se Aliyah: skakel in die eerste kommentaar.",
    ])
    com = f"Today’s Aliyah / Vandag se Aliyah: {SITE}"
    res.append({"n": a["aliyah"], "date": a["date"], "caption": cap, "comment": com})
    open(f"{out}/fb-{a['aliyah']}.txt", "w").write(
        "FACEBOOK POST (copy everything between the lines)\n" + "—" * 20 + "\n" + cap + "\n" + "—" * 20 +
        "\n\nFIRST COMMENT (post this as a comment straight after publishing)\n" + "—" * 20 + "\n" + com + "\n" + "—" * 20 + "\n")
json.dump(res, open(f"{out}/fb.json", "w"), ensure_ascii=False, indent=1)
for r in res: print(r["n"], len(r["caption"]))
