import {chromium} from 'playwright';
import assert from 'node:assert/strict';
const browser = await chromium.launch({
  executablePath:process.env.TEST_BROWSER_PATH,
  headless:true,
});
try {
  const page = await browser.newPage();
  await page.goto(process.env.TEST_BASE_URL || 'http://127.0.0.1:8000');
  await page.getByLabel('계정').fill('demo');
  await page.getByLabel('비밀번호').fill('Demo-Contract-2026!');
  await page.getByRole('button',{name:'로그인',exact:true}).click();
  await page.getByLabel('계약명',{exact:true}).fill('가상 브라우저 지급 계약 '+Date.now());
  const source = '가상 자료. 구매자는 2032-02-29까지 대금을 지급한다.';
  await page.getByLabel('원문 파일').setInputFiles({name:'browser-demo.txt',mimeType:'text/plain',buffer:Buffer.from(source)});
  await page.getByRole('button',{name:'계약 등록',exact:true}).click();
  await page.getByRole('heading',{name:'계약 원문'}).waitFor();
  await page.getByRole('button',{name:'근거 선택'}).click();
  await page.getByLabel('계약상 의무 주체').fill('구매자');
  await page.getByLabel('의무 행위').fill('대금 지급');
  await page.getByLabel('기한 유형').selectOption('fixed');
  await page.getByLabel('고정일',{exact:true}).fill('2032-02-29');
  await page.getByRole('button',{name:'의무 저장'}).click();
  await page.getByRole('heading',{name:'의무 상세'}).waitFor();
  await page.getByRole('button',{name:'문단 1 · '+source}).click();
  assert.match(await page.locator('#block-1').getAttribute('class'),/highlight/);
  await page.getByLabel('내부 담당자').fill('가상 담당자');
  await page.getByRole('button',{name:'의무 저장'}).click();
  await page.getByText('검토 중 · 미착수',{exact:true}).first().waitFor();
  await page.getByLabel('검토 메모').fill('브라우저 원문 대조');
  await page.getByRole('button',{name:'승인',exact:true}).click();
  await page.getByRole('heading',{name:'이행 기록'}).waitFor();
  await page.getByRole('button',{name:'일정',exact:true}).click();
  await page.getByRole('cell',{name:'2032-02-29',exact:true}).first().waitFor();
  await page.getByLabel('보기').selectOption('month');
  await page.getByLabel('조회 월').fill('2032-02');
  await page.locator('.calendar').getByText('대금 지급',{exact:true}).first().waitFor();
  await page.getByRole('button',{name:'계약',exact:true}).click();
  await page.getByLabel('이행 상태').selectOption('done');
  await page.getByLabel('이행 메모').fill('지출 승인 확인');
  await page.getByLabel('완료 증빙 번호 또는 링크').fill('가상 전표 F-1');
  await page.getByRole('button',{name:'이행 저장'}).click();
  await page.getByText(/증빙 가상 전표 F-1/).waitFor();
  console.log('PASS: register, select and jump to evidence, edit, approve, view table/calendar, complete.');
} finally {
  await browser.close();
}
