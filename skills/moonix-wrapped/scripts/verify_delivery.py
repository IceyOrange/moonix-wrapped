"""Check the actual file being handed off, without executing untrusted HTML."""
import argparse
import json
import re
from pathlib import Path
from build_report import apply_account, build, letter_paragraphs, task_name


def check_writing(data):
    closing=data.get('closing',{})
    fields=[closing.get(key,'').strip() for key in ('response','messageIntro','message')]
    if not letter_paragraphs(fields[-1]):
        raise ValueError('06 缺少信件正文，请填写 closing.message')
    paragraphs=[p for field in fields for p in letter_paragraphs(field)]
    keys=[re.sub(r'[^\w]','',p) for p in paragraphs]
    if len(set(keys))!=len(keys):
        raise ValueError('06 有重复段落，请让后段接住前段的新信息')
    if data['meta'].get('demo'):
        return
    for axis in data.get('persona',{}).get('axes',[]):
        for evidence in axis['evidence']:
            if evidence['kind'] not in ('teamContext','organizationBehavior') and not evidence.get('choice'):
                raise ValueError(axis['key']+' 缺少逐条 choice，请依据本人表达复核')
    for example in ('demo','interactive'):
        sample=json.loads((Path(__file__).resolve().parents[1]/'examples'/(example+'.json')).read_text(encoding='utf-8'))
        if any(len(key)>=18 and key in re.sub(r'[^\w]','',str(sample['closing'])) for key in keys):
            raise ValueError('06 沿用了示例段落，请根据本人材料重写')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    target=parser.add_mutually_exclusive_group(required=True)
    target.add_argument('html',type=Path,nargs='?')
    target.add_argument('--check-only',action='store_true',
                        help='Check report inputs offline without a browser or writing any files')
    parser.add_argument('--todos',type=Path)
    parser.add_argument('--account-info',type=Path)
    args=parser.parse_args()
    data=json.loads(args.data.read_text(encoding='utf-8'))
    if args.account_info:
        data=apply_account(data,json.loads(args.account_info.read_text(encoding='utf-8')))
    pages=json.loads(args.todos.read_text(encoding='utf-8')) if args.todos else None
    expected=build(data,system_fonts=True,todo_pages=pages)
    check_writing(data)
    if pages is None and not data['meta'].get('demo') and any(
            task_name(m) for m in data['metrics']):
        raise SystemExit('请提供 --todos 对应的完整个人待办分页。无法核对时，请省略两项待办统计。')
    notes=data.get('reflections',{})
    invites=notes.get('invites',[])
    quotes=data.get('myQuotes',[])
    if len([line for line in notes.get('hello','').splitlines() if line.strip()])<3:
        raise SystemExit('请用三行分别填写 reflections.hello 的称呼、问候和来意。')
    if quotes and len(invites)!=len(quotes):
        raise SystemExit('请为 myQuotes 中的每句原话配一条 reflections.invites 邀请语。')
    if any(not t.strip() for t in invites) or len(set(t.strip() for t in invites))!=len(invites):
        raise SystemExit('请检查邀请语，不能留空或重复。')
    if not data['meta'].get('demo'):
        for example in ('demo','interactive'):
            sample=json.loads((Path(__file__).resolve().parents[1]/'examples'/(example+'.json')).read_text(encoding='utf-8'))
            if notes['hello']==sample['reflections']['hello'] or set(invites).intersection(sample['reflections']['invites']):
                raise SystemExit('请为本人重写问候与邀请语，避免沿用示例。')
    if args.check_only:
        print('输入检查通过。还需生成网页和图片并验收交付文件。')
        return
    actual=args.html.read_text(encoding='utf-8')
    track=expected.split('src="data:audio/mpeg;base64,',1)[1].split('"',1)[0]
    if 'src="data:audio/mpeg;base64,'+track+'"' not in actual:
        raise SystemExit('Missing or modified piano track')
    for key in ['report.css','report.js']:
        if (Path(__file__).resolve().parents[1]/'assets'/key).read_text(encoding='utf-8') not in actual:
            raise SystemExit('Missing or modified '+key)
    def payload(html):
        start='<script id="report-data" type="application/json">'
        if html.count(start)!=1:
            raise ValueError('缺少唯一的报告数据，请用本次输入重新生成网页。')
        return html.split(start,1)[1].split('</script>',1)[0]
    if payload(actual)!=payload(expected):
        raise SystemExit('Data or calibration differs from the current build')
    from report_bundle import verify
    verify(args.html)
    print('Verified HTML, share card, opening, six chapters and ZIP.')


if __name__=='__main__':
    from zipfile import BadZipFile
    try:
        main()
    except (ValueError, OSError, BadZipFile) as exc:
        raise SystemExit('检查未通过，'+str(exc)) from None
