import json
import unittest
from build_report import ROOT, build, with_todos


class Delivery(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'examples/interactive.json').read_text())
        self.data['metrics'][2]['value']='0'
        self.item=dict(id='private-id',adoption_status='accepted',completed=True)
        self.page=dict(action_items=[self.item],has_more=False,total_count=1,recommended_count=9)

    def test_unknown(self):
        with self.assertRaisesRegex(ValueError,'Unverified zero'):build(self.data)
        for page in [{},dict(self.page,has_more=True),dict(self.page,total_count=2)]:
            with self.assertRaises(ValueError):with_todos(self.data,page)

    def test_verified_zero(self):
        self.data['metrics'][3]['value']='0'
        data=with_todos(self.data,dict(self.page,action_items=[],total_count=0))
        self.assertEqual([m['value'] for m in data['metrics'][-2:]],['0','0'])

    def test_aliases_and_conflicts(self):
        self.data['metrics'][2].update(label=' 代办数 ',value='0')
        self.data['metrics'][3].update(label='已完成数',value='1')
        with self.assertRaisesRegex(ValueError,'contradict'):
            with_todos(self.data,dict(self.page,action_items=[],total_count=0))
        for wrapper in ('data','structuredContent','pages'):
            result=with_todos(self.data,{wrapper:self.page})
            self.assertEqual([(m['label'],m['value']) for m in result['metrics'][2:]],
                             [('我的待办','1'),('标记完成','1')])

    def test_query_errors_and_filters(self):
        for bad in (dict(self.page,isError=True),dict(self.page,completed=False)):
            with self.assertRaises(ValueError):with_todos(self.data,bad)
        wrapped={'structuredContent':{'data':{'pages':[self.page]}}}
        self.assertEqual(with_todos(self.data,wrapped)['metrics'][-2]['value'],'1')

    def test_overlap(self):
        pages=[dict(self.page,has_more=True,total_count=2),
               dict(self.page,total_count=2,action_items=[self.item,dict(self.item,id='second',completed=False)])]
        self.assertEqual([m['value'] for m in with_todos(self.data,pages)['metrics'][-2:]],['2','1'])
        self.assertNotIn('private-id',build(self.data,system_fonts=True,todo_pages=pages))

    def test_scenes(self):
        fs=self.data['persona']['facets']
        fs.append(fs[0])
        with self.assertRaisesRegex(ValueError,'Repeated scene'):build(self.data,todo_pages=self.page)

    def test_editorial_review(self):
        from verify_delivery import check_writing
        check_writing(self.data)
        self.data['meta']['demo']=False
        with self.assertRaisesRegex(ValueError,'示例段落'):check_writing(self.data)
        self.data['closing']={'message':'好久没见。\n\n新年一起去走走吧。'}
        check_writing(self.data)
        self.data['closing']['sourceIds']=['one','two']
        check_writing(self.data)
        with self.assertRaisesRegex(ValueError,'正文'):
            check_writing(dict(self.data,closing={'message':' '}))
        self.data['closing']['message']='祝你开心。\n\n祝你开心。\n\n新年快乐。'
        with self.assertRaisesRegex(ValueError,'重复段落'):check_writing(self.data)


class PrivateReport(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'examples/interactive.json').read_text(encoding='utf-8'))

    def test_private_review_stays_out_of_html_and_citations_still_work(self):
        old=self.data['sources'][0]['id']
        private='private-journal-token'
        data=json.loads(json.dumps(self.data).replace('"'+old+'"','"'+private+'"'))
        data['persona']['axes'][0]['evidence'][0]['attributionReason']='private-speaker-reason'
        snapshot=json.dumps(data)
        scores={}
        html=build(data,system_fonts=True,scores_out=scores)
        self.assertEqual(json.dumps(data),snapshot)
        for marker in (private,'private-speaker-reason','"evidence":','"attributionReason":','"detailExcerpt":'):
            self.assertNotIn(marker,html)
        result=json.loads(html.split('<script id="report-data" type="application/json">')[1].split('</script>')[0])
        refs={s['id']:s for s in result['sources']}
        self.assertEqual(len(refs),len(data['sources']))
        for q in result['myQuotes']:
            self.assertIn(q['text'],refs[q['sourceIds'][0]]['excerpt'])
        for partner in result['partners']:
            self.assertTrue(set(partner['sourceIds'])<=refs.keys())
        for axis in result['persona']['axes']:
            score=scores[axis['key']]
            self.assertIn('checks',score)
            self.assertEqual(axis['score'],{'fillPercent':score['fillPercent']})

    def test_ambiguous_source_is_rejected(self):
        self.data['sources'].append(self.data['sources'][0].copy())
        with self.assertRaisesRegex(ValueError,'unique'):
            build(self.data,system_fonts=True)

    def test_preflight_without_browser_or_output_files(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import subprocess
        import sys
        with TemporaryDirectory() as tmp:
            data=Path(tmp)/'输入.json'
            command=[sys.executable,'-S',str(ROOT/'scripts/verify_delivery.py'),str(data),'--check-only']
            def check():
                data.write_text(json.dumps(self.data),encoding='utf-8')
                return subprocess.run(command,cwd=tmp,capture_output=True,text=True)
            ok=check()
            self.assertEqual(ok.returncode,0,ok.stderr)
            self.data['reflections']['invites'].pop()
            bad=check()
            self.assertNotEqual(bad.returncode,0)
            self.assertIn('invites',bad.stderr)
            self.assertNotIn('Traceback',bad.stderr)
            self.assertEqual(list(Path(tmp).iterdir()),[data])
