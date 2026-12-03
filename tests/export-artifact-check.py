"""Validate artifacts downloaded from tests/export-formats.html (synthetic data only)."""
from pathlib import Path
import argparse,zipfile,json,re,xml.etree.ElementTree as E
from html.parser import HTMLParser
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);args=p.parse_args()
root=args.directory
asm='loop:\n    lw   t0, 0(a0)    # load word\n    add  t1, t0, a1\n\n    sw   t1, 0(a0)\n    bnez t1, loop'
code_blocks = [
    asm,
    'start:\n    addi a0, a0, 4\n    ret',
    'sum:\n\tadd a0, a0, a1\n\tret\n',
    'ADD R1,R2,R3\n\n    MUL R4,R1,R5',
    'next:\n\tADDI R1,R1,4\n\n\tRET',
    'def total(values):\n\tresult = sum(values)\n\n\treturn result\n',
    'assign sum = a + b;\n\nalways @(posedge clk)\n    q <= sum;',
    'if (count < limit) {\n    count++;\n\n}',
    "printf '%s\\n' \\\n    \"$first\" \\\n\n    \"$last\"",
    'load:\n\n\n    ret',
    'LOAD R1,0(R2)\n\nSTORE R1,0(R3)',
    'loop:\n    lw    $t0, 0($a0)\n    addiu $a0, $a0, 4\n\n    bne   $a0, $a1, loop\n    nop',
    'template<typename T>\nauto adjust(T x) {\n'
    '    const auto inc = [offset = T{2}](T n) { return n + offset; };\n\n'
    '    const char* marker = R"(```)";\n    return inc(x);\n}',
    '\n'.join(f'    addi t0, t0, 1    # LINE-{i:03d}' for i in range(1, 66)),
    'check:\n\t\t@echo done  \n\n',
]
txt = (root/'ASM-export.txt').read_text(encoding='utf-8-sig')
assert all(block in txt for block in code_blocks)
class HtmlCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.code_blocks = []
        self.current = None

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        assert tag not in ['script','iframe','object','embed'],tag
        if tag=='img':assert attrs.get('src','').startswith('data:image/'),attrs
        if tag == 'pre': self.current = []

    def handle_data(self, data):
        if self.current is not None: self.current.append(data)

    def handle_endtag(self, tag):
        if tag == 'pre' and self.current is not None:
            self.code_blocks.append(''.join(self.current))
            self.current = None

html=(root/'ASM-export.html').read_text()
check=HtmlCheck()
check.feed(html)
assert check.code_blocks == code_blocks and 'default-src' in html
with zipfile.ZipFile(root/'ASM-export.docx') as z:
    assert z.testzip() is None
    xml=E.fromstring(z.read('word/document.xml'))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    text_tag=f'{{{ns["w"]}}}t'
    tab_tag=f'{{{ns["w"]}}}tab'
    paragraphs=[''.join('\t' if n.tag == tab_tag else n.text or ''
                        for n in p.iter() if n.tag in [text_tag, tab_tag])
                for p in xml.findall('.//w:p',ns)]
    for block in code_blocks:
        lines = block.split('\n')
        assert any(paragraphs[i:i+len(lines)] == lines for i in range(len(paragraphs))), block
    assert len(xml.findall('.//m:f',ns))>=1
    assert len(xml.findall('.//m:rad',ns))>=1
    assert len(xml.findall('.//w:tbl',ns))>=1
    assert any(x.endswith('.svg') for x in z.namelist())
    assert any(x.endswith('.png') for x in z.namelist())
print(f'PASS: all {len(code_blocks)} code blocks in HTML/TXT/DOCX, DOCX equations/tables/SVG/PNG and ZIP CRC')

if (root/'ASM-export.json').exists():
    data=json.loads((root/'ASM-export.json').read_text())
    assert all(block in data['messages'][0]['text'] for block in code_blocks)
    print(f'PASS: all {len(code_blocks)} code blocks in JSON')
if (root/'ASM-export.md').exists():
    md = (root/'ASM-export.md').read_text()
    for block in code_blocks:
        fence = '`' * (max([2] + [len(run) for run in re.findall(r'`+', block)]) + 1)
        fenced = fence+'\n'+block+('' if block.endswith('\n') else '\n')+fence
        if '$t0' in block:
            fenced = '1. MIPS example\n\n' + '\n'.join('   '+line if line else '' for line in fenced.split('\n'))
        if block.startswith('template<'):
            fenced = '> C++ example\n> \n' + '\n'.join('> '+line for line in fenced.split('\n'))
        assert fenced in md, fenced
    print(f'PASS: all {len(code_blocks)} fenced code blocks in Markdown')
