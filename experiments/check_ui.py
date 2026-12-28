from playwright.sync_api import sync_playwright
from pathlib import Path
import os
import shutil
base = Path(__file__).resolve().parent
browser = os.environ.get('CHROMIUM_PATH') or shutil.which('chromium')
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=browser, headless=True)
 for width,height in [(390,844),(1280,920),(320,765)]:
  pg=br.new_page(viewport=dict(width=width,height=height))
  pg.on("pageerror",lambda e: print(e))
  pg.goto((base / "MathDB_pilot/MathDB_pairs.html").as_uri())
  print(width,pg.evaluate('document.documentElement.scrollWidth'),pg.locator('#status').inner_text())
  assert pg.evaluate('document.documentElement.scrollWidth')<=width
  assert pg.locator('.row button').count()==225
  if width==390 and os.environ.get('SCREENSHOT_PATH'):pg.screenshot(path=os.environ['SCREENSHOT_PATH'], full_page=True)
  for t,b in [(2,5),(0,5),(3,6)]:
   pg.locator(f'#tabs [data-t="{t}"]').click()
   assert pg.locator('#status').inner_text().startswith(f'{b} selected. All')
   pg.locator('#fail').click()
   assert 'uncovered' in pg.locator('#status').inner_text()
   pg.locator('#clear').click()
   pg.locator('#tree [data-i="3"]').click()
   assert pg.locator('#status').inner_text().startswith('1 selected.')
  pg.locator('#chooser').select_option('27,11')
  assert '20, path 19' in pg.locator('#readout').inner_text()
  pg.locator('.row button[data-n="4"]').click()
  assert '1, path 2' in pg.locator('#readout').inner_text()
  print("ok")
  pg.close()
 for width in [390,1280]:
  pg=br.new_page(viewport=dict(width=width,height=920))
  errors=[]
  pg.on('pageerror',lambda e: errors.append(str(e)))
  pg.goto((base / 'MathDB_prueba/MathDB_comparacion.html').as_uri()+'#en')
  assert pg.locator('#picker option').count()==257
  assert pg.locator('#family .chip').count()==10
  pg.locator('#presets button').nth(2).click()
  assert 'nine other violations' in pg.locator('#extra').inner_text()
  assert '5, 9, 14' in pg.locator('#pair').inner_text()
  pg.locator('#families button').nth(1).click()
  assert pg.locator('#family .chip').count()==20
  pg.locator('#es').click()
  assert 'otros 19' in pg.locator('#familytext').inner_text()
  pg.locator('#en').click()
  pg.locator('#presets button').nth(4).click()
  assert 'Shivam Patel' in pg.locator('#extra').inner_text()
  assert pg.evaluate('document.documentElement.scrollWidth')<=width
  assert not errors, errors
  print('Comparison view',width,'ok')
  pg.close()
 br.close()
