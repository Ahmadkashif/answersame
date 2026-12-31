"""The demo page: an exam sheet marked in pen."""
from html import escape

CSS = """
*{box-sizing:border-box}body{margin:0;background:#cfd8e3;color:#1c2a44;font:18px/32px 'Bitstream Charter','Iowan Old Style',Cambria,Georgia,serif}
main{max-width:900px;margin:32px auto;background:#fffef9 repeating-linear-gradient(#0000 0 31px,#cfe0f2 31px 32px);box-shadow:0 2px 14px #5a6b8055;padding:32px 40px 64px 92px;position:relative}
main:before{content:"";position:absolute;left:68px;top:0;bottom:0;border-left:2px solid #e9a3a3}
h1{font-size:clamp(30px,6vw,46px);line-height:64px;margin:0}h2{font-size:25px;line-height:32px;margin:64px 0 0}p{margin:0 0 32px;max-width:64ch}
ol{list-style:none;margin:32px 0;padding:0}li{margin:0 0 32px;position:relative;padding-right:150px}li b{font-weight:600}li .q{display:block;color:#51617c}
.m{position:absolute;right:0;top:32px;font:italic 700 21px/32px 'Segoe Print','Bradley Hand','Comic Sans MS',cursive,serif;text-align:right;width:140px}
.same .m{color:#1b7a3d}.different .m{color:#c0271c}.ask .m{color:#9a5b00}.why{display:block;font-size:16px;color:#51617c}
.score{font-size:22px;color:#c0271c;font-style:italic}table{border-collapse:collapse;width:100%;margin:0 0 32px}td,th{text-align:left;padding:0 8px 0 0;font-weight:400;vertical-align:top}td:last-child{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}tr.us td{font-weight:700;color:#1b7a3d}
.small{font-size:16px;color:#46556f}@media(max-width:620px){main{margin:0;padding:32px 18px 64px 40px}main:before{left:26px}li{padding-right:0}.m{position:static;display:block;text-align:left;width:auto}h1{line-height:40px;padding-bottom:24px}}
"""
MARK = {"same": "✓ same", "different": "✗ different", "ask a person": "? ask a person"}


def page(rows: list[dict], s: dict, m: dict) -> str:
    items = "".join(
        f'<li class="{r["verdict"].split()[0]}"><span class="q">{i}. {escape(r["question"])}</span>Right: <b>{escape(r["right"])}</b><br>Given: <b>{escape(r["given"])}</b><span class="m">{MARK[r["verdict"]]}</span><span class="why">{escape("; ".join(r["reasons"]))}</span></li>'
        for i, r in enumerate(rows, 1))
    a, c, t = m["score"], m["counts"], m["per_rating"]
    pc = lambda x: f"{100 * x:.1f}%"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>answersame: is it the same answer?</title><style>{CSS}</style><main>
<h1>Same answer, other words?</h1>
<p>Tests of AI systems often mark a right answer wrong because it is written another way. answersame compares a short answer with the correct one and marks it same, different, or worth a person’s look.</p>
<h2>Ten made-up answers, marked</h2><ol>{items}</ol>
<p class="score">Exact text match finds {s['exact']} of {s['answers']} right. answersame finds {s['same']}, and passes {s['ask a person']} to a person.</p>
<p>The last mark can be argued with: it does not know that 30 days is about one month.</p>
<h2>How often does it agree with people?</h2>
<p>Tested on {m['pairs']:,} answer pairs that people had judged, from questions it never saw.</p>
<table><tr><td>Exact text match</td><td>{pc(a['exact'])}</td></tr><tr><td>Counting shared words, best cut-off</td><td>{pc(a['words'])}</td></tr><tr class="us"><td>answersame, forced to choose every time</td><td>{pc(a['small'])}</td></tr><tr class="us"><td>answersame, when it gives a firm verdict</td><td>{pc(a['firm'])}</td></tr></table>
<p>It passes {pc(a['asked'])} of the pairs to a person. Of the {sum(c['same']):,} pairs it called the same, people disagreed with {c['same'][1]}. Of the {sum(c['different']):,} it called different, people disagreed with {c['different'][0]}.</p>
<p>Google’s own model for this task reads text with about 110 million settings. Its paper reports {pc(t['bem_published'])}, counted over single ratings. Counted that way, answersame gets {pc(t['small'])}.</p>
<p class="small">No language model runs here: it is 150 small decision trees in plain Python. The test answers are short phrases taken from Wikipedia passages, so expect less on long or freely worded answers. I did not run Google’s model myself. Data: Answer Equivalence, Google Research, Apache 2.0.</p>
</main></html>"""
