"""Optional browser and reference PDF checks. Run with --browser msedge or chrome."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import pymupdf
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'scripts'))
from render import compile_chart

parser = argparse.ArgumentParser()
parser.add_argument('--browser')
args = parser.parse_args()
pages = 0
for file in (root/'references/examples').glob('*.pdf'):
    with pymupdf.open(file) as doc:
        for page in doc:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(.5,.5), colorspace=pymupdf.csGRAY)
            assert min(pix.samples) < 100, file
            pages += 1
assert pages == 21
with TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser = pw.chromium.launch(channel=args.browser)
    for name in ['example','compound']:
        chart = json.loads((root/'assets'/f'{name}.json').read_text(encoding='utf-8-sig'))
        path = Path(tmp)/f'{name}.html'
        path.write_text(compile_chart(chart), encoding='utf8')
        a = browser.new_page(viewport={'width':980,'height':850})
        errors = []
        a.on('pageerror', lambda e: errors.append(e))
        a.context.set_offline(True)
        a.goto(path.as_uri())
        a.evaluate('document.fonts.ready')
        assert not a.evaluate("document.querySelector('#score').innerHTML.includes('NaN')")
        a.click('summary')
        a.uncheck('#showAnglo')
        assert not a.is_visible('#pip')
        a.check('#showAnglo')
        assert a.is_visible('#pip')
        a.check('#mapToggle')
        assert a.locator('#used .held').count() == a.evaluate("used.size")
        assert not a.locator('.bar-number').first.is_visible()
        a.check('#numbers')
        assert a.locator('.bar-number:visible').count() == 4
        for shape in a.locator('.shape').all():
            shape.evaluate('b=>b.click()')
            assert a.locator('.lit').count() == shape.locator('.held').count()
        a.click('#reset')
        a.click('#toggle')
        a.wait_for_function('playing && ctx.state==="running" && voices.length')
        # Check presentation time against the audio clock at two speeds.
        for bpm in (95, 160):
            a.eval_on_selector('#bpm', "(el,n)=>{el.value=n;el.dispatchEvent(new Event('input'))}", bpm)
            a.wait_for_function("audibleTime()>epoch+.4")
            assert a.evaluate("""()=>{
                const expected=origin+(audibleTime()-epoch)*speed
                return Math.abs(pass*W+t%W-expected)<speed*.08 &&
                    nextStep>origin+(ctx.currentTime-epoch)*speed
            }""")
        a.click('#fold')
        a.click('#toggle')
        assert not a.evaluate('playing')
        a.click('#fold')
        a.click('summary')
        a.uncheck('#acc')
        assert a.evaluate('active().every(e=>e[3])')
        a.check('#acc')
        if name == 'compound':
            assert a.evaluate('order') == [0,1,2,0,1,3]
            a.evaluate('go(35.7);start()')
            a.wait_for_function('pass===3 && t<5')
            a.evaluate('go(23.7);pass=4;start()')
            a.wait_for_function('pass===5 && t>=36')
            a.evaluate('stop()')
        # Simulate a host that ignores window.print without throwing.
        a.evaluate("window.print=()=>{}")
        a.click('#print')
        with a.expect_download() as saved:
            a.click('#saveScore')
        offline = Path(tmp)/'printable.html'
        saved.value.save_as(offline)
        sheet = browser.new_page()
        sheet.goto(offline.as_uri())
        assert sheet.locator('.bar-number:visible').count() == 4
        assert sheet.locator('#rail,#pip,script').count() == 0
        with pymupdf.open(stream=sheet.pdf(format='Letter'),filetype='pdf') as doc:
            assert len(doc)==1 and chart['title'] in doc[0].get_text()
        sheet.close()
        for fmt in ('Letter','A4'):
            with pymupdf.open(stream=a.pdf(format=fmt),filetype='pdf') as doc:
                assert len(doc)==1 and chart['title'] in doc[0].get_text()
        assert not errors, errors
        a.close()
    for meter, width in [('2/4',4), ('3/4',6), ('9/8',9), ('12/8',12)]:
        chart = dict(title='Meter check',meter=meter,pickup=1,bars=[
            dict(melody=[[0,1,'-4']]),dict(melody=[[0,width,'4']])])
        path = Path(tmp)/'meter.html'
        path.write_text(compile_chart(chart),encoding='utf8')
        a = browser.new_page()
        errors = []
        a.on('pageerror',lambda e:errors.append(e))
        a.goto(path.as_uri())
        a.click('summary')
        a.check('#numbers')
        assert a.locator('.bar-number').all_text_contents()==['1']
        assert a.locator('.pull-span').count()==1
        assert not errors
        a.close()
    browser.close()
print('Checked 21 reference pages and two offline player fixtures')
