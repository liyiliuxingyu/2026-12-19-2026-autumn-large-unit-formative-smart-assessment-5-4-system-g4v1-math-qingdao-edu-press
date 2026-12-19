#!/usr/bin/env python3
import re, os, sys
from pathlib import Path

ROOT = Path('/root/workspace/math4')

def read_group(s, i):
    if i >= len(s) or s[i] != '{':
        raise ValueError('not a group at %d: %r' % (i, s[i:i+40]))
    start = i
    depth = 0
    while i < len(s):
        c = s[i]
        if c == '%' and (i == 0 or s[i-1] != '\\'):
            j = s.find('\n', i)
            i = len(s) if j == -1 else j + 1
            continue
        if c == '\\':
            i += 2
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return s[start+1:i], i+1
        i += 1
    raise ValueError('unbalanced group')

def skip_ws(s, i):
    while i < len(s) and s[i].isspace():
        i += 1
    return i

def extract_newcommands(s):
    defs, spans = [], []
    pos = 0
    pat = re.compile(r'\\newcommand\b')
    while True:
        m = pat.search(s, pos)
        if not m:
            break
        i = m.end()
        i = skip_ws(s, i)
        if i < len(s) and s[i] == '*':
            i = skip_ws(s, i+1)
        if i < len(s) and s[i] == '{':
            _, i = read_group(s, i)
        elif i < len(s) and s[i] == '\\':
            i += 1
            while i < len(s) and (s[i].isalpha() or s[i] == '@'):
                i += 1
        else:
            pos = m.end()
            continue
        i = skip_ws(s, i)
        while i < len(s) and s[i] == '[':
            j = s.find(']', i)
            if j == -1:
                break
            i = skip_ws(s, j+1)
        if i < len(s) and s[i] == '{':
            _, end = read_group(s, i)
            spans.append((m.start(), end))
            defs.append(s[m.start():end])
            pos = end
        else:
            pos = m.end()
    cleaned = s
    for a, b in reversed(spans):
        cleaned = cleaned[:a] + cleaned[b:]
    return defs, cleaned

def remove_command_with_group(s, name):
    m = re.search(r'\\' + name + r'\s*\{', s)
    if not m:
        return s, None
    body, end = read_group(s, m.end()-1)
    return s[:m.start()] + s[end:], body

HEAD_RE = re.compile(r'([一二三四五六]、[^{}\n]*?共\s*\d+\s*分[^{}\n]*)')

def parse_sections(text):
    # text excludes testhead and newcommand blocks
    matches = list(HEAD_RE.finditer(text))
    records = []
    for m in matches:
        ls = text.rfind('\n', 0, m.start()) + 1
        le = text.find('\n', m.end())
        if le == -1:
            le = len(text)
        # assert heading text does not span lines (it shouldn't)
        if '\n' in m.group(1):
            raise ValueError('heading spans lines')
        records.append({'heading': m.group(1), 'line_start': ls, 'line_end': min(le+1, len(text))})
    for i, rec in enumerate(records):
        rec['content'] = text[rec['line_end']:(records[i+1]['line_start'] if i+1 < len(records) else len(text))]
    return records

def parse_answers(text):
    # remove answerchapter
    text, _ = remove_command_with_group(text, 'answerchapter') if False else (text, None)
    # manual: find answerchapter and remove it
    m = re.search(r'\\answerchapter\s*\{', text)
    if m:
        # skip two groups
        _, i = read_group(text, m.end()-1)
        i = skip_ws(text, i)
        if i < len(text) and text[i] == '{':
            _, i = read_group(text, i)
        text = text[:m.start()] + text[i:]
    headings = list(re.finditer(r'\\answerpart\s*\{', text))
    sections = []
    for idx, hm in enumerate(headings):
        head, hend = read_group(text, hm.end()-1)
        nxt = headings[idx+1].start() if idx+1 < len(headings) else len(text)
        body = text[hend:nxt]
        items = []
        pos = 0
        while True:
            am = re.search(r'\\ansitem\s*\{', body[pos:])
            if not am:
                break
            astart = pos + am.start()
            label, i = read_group(body, astart + len('\\ansitem') + (am.end() - am.start() - len('\\ansitem')))
            # easier: re-locate group start
            j = body.find('{', astart)
            label, i = read_group(body, j)
            i2 = skip_ws(body, i)
            if i2 >= len(body) or body[i2] != '{':
                raise ValueError('ansitem second arg missing')
            content, end = read_group(body, i2)
            items.append({'label': label, 'content': content})
            pos = end
        sections.append({'heading': head, 'items': items, 'body': body})
    return sections

# fix parse_answers helper for ansitem start
def parse_answers2(text):
    m = re.search(r'\\answerchapter\s*\{', text)
    if m:
        _, i = read_group(text, m.end()-1)
        i = skip_ws(text, i)
        if i < len(text) and text[i] == '{':
            _, i = read_group(text, i)
        text = text[:m.start()] + text[i:]
    headings = list(re.finditer(r'\\answerpart\s*\{', text))
    sections = []
    for idx, hm in enumerate(headings):
        head, hend = read_group(text, hm.end()-1)
        nxt = headings[idx+1].start() if idx+1 < len(headings) else len(text)
        body = text[hend:nxt]
        items = []
        pos = 0
        while True:
            am = re.search(r'\\ansitem\s*\{', body[pos:])
            if not am:
                break
            astart = pos + am.start()
            brace = body.find('{', astart)
            label, i = read_group(body, brace)
            i2 = skip_ws(body, i)
            if i2 >= len(body) or body[i2] != '{':
                raise ValueError('ansitem second arg missing in section ' + head)
            content, end = read_group(body, i2)
            items.append({'label': label, 'content': content})
            pos = end
        sections.append({'heading': head, 'items': items, 'body': body})
    return sections

BASE_MARK = r'\\(?:q|tq|qright|qplain|qwithfig|qsideXVIII)\s*\{'
SCORE_MARK = r'\\scorebox\s*\\textbf\{\d'

def markers_for(test_no, content):
    pat = BASE_MARK
    if test_no == 11:
        pat += '|' + SCORE_MARK
    if test_no == 7:
        pat += r'|\\QSTARTVIII\b'
    return list(re.finditer(pat, content))

def strip_page_layout(s):
    s = re.sub(r'\\newpage\b', '', s)
    s = re.sub(r'\\clearpage\b', '', s)
    s = s.replace('\\setlength{\\hangafter}{1}', '\\hangafter=1')
    return s

def split_questions(content, test_no):
    ms = markers_for(test_no, content)
    if not ms:
        return [], content
    prefix = content[:ms[0].start()]
    blocks = []
    for i, m in enumerate(ms):
        end = ms[i+1].start() if i+1 < len(ms) else len(content)
        blocks.append(content[m.start():end])
    if prefix:
        blocks[0] = prefix + blocks[0]
    return blocks, ''

def clean_prefix(prefix):
    # drop unmatched endgroup (e.g. after test5 heading group was removed)
    if '\\begingroup' not in prefix:
        prefix = re.sub(r'\\endgroup\b', '', prefix)
    return prefix

def extract_subq_args(s):
    args = []
    for m in re.finditer(r'\\subq\s*\{', s):
        brace = s.find('{', m.start())
        arg, _ = read_group(s, brace)
        args.append(arg)
    return args

def extract_center_block(s):
    a = s.find('\\begin{center}')
    if a == -1:
        return ''
    b = s.find('\\end{center}', a)
    if b == -1:
        return ''
    return s[a:b+len('\\end{center}')]

def main():
    out_dir = ROOT / 'inline_answers'
    out_dir.mkdir(exist_ok=True)
    report = []
    for n in range(1, 27):
        tpath = ROOT / 'tests' / f'test{n:02d}.tex'
        apath = ROOT / 'answers' / f'ans{n:02d}.tex'
        t = tpath.read_text(encoding='utf-8')
        a = apath.read_text(encoding='utf-8')
        if n == 5:
            # remove the decorative group around the fourth section heading
            lines = []
            for line in t.splitlines(True):
                if line.strip() in ('\\begingroup', '\\endgroup'):
                    continue
                if '\\xeCJKsetup{CJKecglue={\\hskip 0.05em plus 0.05em minus 0.05em}}' in line:
                    continue
                lines.append(line)
            t = ''.join(lines)
        defs, t = extract_newcommands(t)
        t, test_title = remove_command_with_group(t, 'testhead')
        if n == 8:
            t = t.replace('{\\linespread{1.38}\\selectfont\n', '', 1)
            t = t.rstrip()
            if t.endswith('}'):
                t = t[:-1] + '\n'
        t = t.replace('\r\n', '\n')
        tsecs = parse_sections(t)
        setup = ''
        if tsecs:
            cand = t[:tsecs[0]['line_start']]
            if ('\\tikzset' in cand) or ('\\xeCJKDeclareCharClass' in cand):
                setup = cand.strip()
        am = re.search(r'\\answerpart\s*\{', a)
        apre = a[:am.start()] if am else ''
        cm = re.search(r'\\answerchapter\s*\{', apre)
        if cm:
            _, ci = read_group(apre, cm.end()-1)
            ci = skip_ws(apre, ci)
            if ci < len(apre) and apre[ci] == '{':
                _, ci = read_group(apre, ci)
            apre = apre[:cm.start()] + apre[ci:]
        apre = apre.strip()
        asecs = parse_answers2(a)
        if len(tsecs) != len(asecs):
            print('SECTION COUNT MISMATCH', n, len(tsecs), len(asecs))
            continue
        # add sentinel before test7 question 8 table
        for i, sec in enumerate(tsecs):
            sec['content'] = sec['content'].replace('\\newpage', '')
            if n == 7 and i == 0:
                old = r'\begin{tabular}[t]{@{}p{84mm}@{\hspace{1.5mm}}p{30mm}@{}}'
                if old in sec['content']:
                    sec['content'] = sec['content'].replace(old, '\\QSTARTVIII\n' + old, 1)
                else:
                    print('WARN test7 table not found')
        lines = []
        for d in defs:
            lines.append(d)
        if setup:
            lines.append(setup)
        if apre:
            lines.append(apre)
        lines.append(r'\interleavedchapter{%d}{%s}' % (n, test_title or ''))
        report.append(f'TEST {n} title={test_title} sections={len(tsecs)} defs={len(defs)}')
        for si, (sec, asec) in enumerate(zip(tsecs, asecs), start=1):
            sec['content'] = strip_page_layout(sec['content'])
            heading = asec['heading']
            items = asec['items']
            qblocks, remainder = split_questions(sec['content'], n)
            # clean prefix on first block
            if qblocks:
                # find prefix = content before first marker
                ms = markers_for(n, sec['content'])
                prefix = clean_prefix(sec['content'][:ms[0].start()])
                suffix_block = qblocks[0][len(sec['content'][:ms[0].start()]):]
                qblocks[0] = prefix + suffix_block
            synthetic = (n, si) in {(7,3), (11,4), (12,3)}
            group = (n, si) in {(11,3), (25,4), (26,4)}
            lines.append(r'\answerpart{%s}' % heading)
            report.append(f'  sec{si} {heading} q={len(qblocks)} a={len(items)} synthetic={synthetic} group={group}')
            if synthetic:
                for it in items:
                    c = it['content'].strip()
                    m = re.match(r'\$([^$]*?)=', c, re.S)
                    if not m:
                        print('SYNTH EXPR FAIL', n, si, it['label'], repr(c[:80]))
                        expr = ''
                    else:
                        expr = m.group(1)
                    lines.append(r'\par\addvspace{1.5mm}\noindent\textbf{%s} $%s$\par' % (it['label'], expr))
                    lines.append(r'\begin{answersolution}')
                    lines.append(r'\textbf{答案与解析}\par\smallskip')
                    lines.append(c)
                    lines.append(r'\end{answersolution}')
            elif group:
                if n == 25 and si == 4:
                    raw = strip_page_layout(sec['content'])
                    subs = extract_subq_args(raw)
                    center = extract_center_block(raw)
                    if len(subs) == len(items) == 2 and center:
                        lines.append(center)
                        for sub, it in zip(subs, items):
                            lines.append(r'\subq{%s}' % sub)
                            lines.append(r'\begin{answersolution}')
                            lab = it['label'].strip()
                            if lab:
                                lines.append(r'\textbf{答案与解析（%s）}\par\smallskip' % lab)
                            else:
                                lines.append(r'\textbf{答案与解析}\par\smallskip')
                            lines.append(it['content'].strip())
                            lines.append(r'\end{answersolution}')
                    else:
                        lines.append(strip_page_layout(sec['content']))
                        for it in items:
                            lines.append(r'\begin{answersolution}')
                            lines.append(r'\textbf{答案与解析}\par\smallskip')
                            lines.append(it['content'].strip())
                            lines.append(r'\end{answersolution}')
                else:
                    lines.append(strip_page_layout(sec['content']))
                    for it in items:
                        lines.append(r'\begin{answersolution}')
                        if len(items) > 1 and it['label'].strip():
                            lines.append(r'\textbf{答案与解析（%s）}\par\smallskip' % it['label'].strip())
                        else:
                            lines.append(r'\textbf{答案与解析}\par\smallskip')
                        lines.append(it['content'].strip())
                        lines.append(r'\end{answersolution}')
            else:
                if len(qblocks) != len(items):
                    print('Q/A COUNT MISMATCH', n, si, len(qblocks), len(items))
                for qb, it in zip(qblocks, items):
                    lines.append(strip_page_layout(qb).strip())
                    lines.append(r'\begin{answersolution}')
                    lines.append(r'\textbf{答案与解析}\par\smallskip')
                    lines.append(it['content'].strip())
                    lines.append(r'\end{answersolution}')
        (out_dir / f'ans{n:02d}.tex').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(report))

if __name__ == '__main__':
    main()
