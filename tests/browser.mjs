import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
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
  await page.locator('#block-1 p').evaluate(element=>{
    const range=document.createRange();
    range.setStart(element.firstChild,element.textContent.indexOf('대금을 지급한다.'));
    range.setEnd(element.firstChild,element.textContent.length);
    const selection=window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  });
  await page.getByRole('button',{name:'선택한 구절 추가'}).click();
  await page.getByRole('button',{name:'문단 1 · 대금을 지급한다.',exact:true}).waitFor();
  await page.getByRole('button',{name:'근거 선택'}).click();
  await page.getByLabel('계약상 의무 주체').fill('구매자');
  await page.getByLabel('의무 행위').fill('대금 지급');
  await page.getByLabel('기한 유형').selectOption('fixed');
  await page.getByLabel('고정일',{exact:true}).fill('2032-02-29');
  await page.getByRole('button',{name:'기한 계산 미리보기',exact:true}).click();
  await page.getByText(/예상 기한 2032-02-29/).waitFor();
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
  await page.getByLabel('새 버전 파일').setInputFiles({
    name:'revision.txt',mimeType:'text/plain',buffer:Buffer.from('가상 자료. 구매자는 2032-03-15까지 대금을 지급한다.')
  });
  await page.getByRole('button',{name:'버전 추가',exact:true}).click();
  await page.getByRole('heading',{name:'수동 의무 등록'}).waitFor();
  await page.getByText('변경 범위 1곳').waitFor();
  await page.getByRole('button',{name:'근거 선택',exact:true}).click();
  await page.getByLabel('의무 행위').fill('대금 지급 갱신');
  await page.getByLabel('기한 유형').selectOption('fixed');
  await page.getByLabel('고정일',{exact:true}).fill('2032-03-15');
  await page.getByLabel('이전 승인 의무').selectOption({label:'v1 · 대금 지급'});
  await page.getByRole('button',{name:'의무 저장',exact:true}).click();
  await page.getByRole('checkbox',{name:/승인 시 이전 의무/}).check();
  await page.getByLabel('검토 메모').fill('종전 일정 대체');
  await page.getByRole('button',{name:'승인',exact:true}).click();
  await page.getByText('승인 · 미착수',{exact:true}).first().waitFor();
  await page.getByRole('combobox',{name:/^문서 버전/}).selectOption({label:'v1 · browser-demo.txt'});
  await page.getByRole('button',{name:/대금 지급 새 버전으로 대체됨/}).click();
  await page.getByText(/증빙 가상 전표 F-1/).waitFor();

  await page.getByRole('button',{name:'← 계약 목록'}).click();
  await page.getByRole('button',{name:/바다 보고/}).click();
  await page.getByRole('button',{name:/월간 보고 후보/}).click();
  await page.getByLabel('검토 메모').fill('회차별 일정 확인');
  await page.getByRole('button',{name:'승인',exact:true}).click();
  await page.getByLabel('반복 회차').selectOption('2027-02-28');
  await page.getByLabel('이행 상태').selectOption('done');
  await page.getByLabel('이행 메모').fill('2월 회차 완료');
  const proof = '가상 시험 파일 증빙';
  await page.getByLabel('증빙 파일',{exact:true}).setInputFiles({
    name:'proof.txt',mimeType:'text/plain',buffer:Buffer.from(proof)
  });
  await page.getByRole('button',{name:'이행 저장'}).click();
  await page.getByRole('button',{name:'proof.txt 받기'}).waitFor();
  assert.match(await page.getByLabel('반복 회차').innerText(),/2027-01-31 · 미착수/);
  assert.match(await page.getByLabel('반복 회차').innerText(),/2027-02-28 · 완료/);
  const downloadPending=page.waitForEvent('download');
  await page.getByRole('button',{name:'proof.txt 받기'}).click();
  const download=await downloadPending;
  assert.equal(await readFile(await download.path(),'utf8'),proof);

  await page.getByRole('button',{name:'설정',exact:true}).click();
  await page.getByLabel('달력 이름').fill('가상 팀 영업일');
  await page.getByRole('button',{name:'달력 만들기',exact:true}).click();
  await page.getByText('달력 버전을 저장했습니다.',{exact:true}).waitFor();
  assert.match(await page.getByLabel('달력 원본').innerText(),/가상 팀 영업일 v1/);
  if(process.env.TEST_OCR_PDF) {
    await page.getByRole('button',{name:'계약',exact:true}).click();
    if(await page.getByRole('button',{name:'← 계약 목록'}).isVisible()) await page.getByRole('button',{name:'← 계약 목록'}).click();
    await page.getByLabel('계약명',{exact:true}).fill('가상 스캔 인식 시험');
    await page.getByLabel('원문 파일').setInputFiles(process.env.TEST_OCR_PDF);
    await page.getByRole('button',{name:'계약 등록',exact:true}).click();
    await page.getByRole('button',{name:'한국어 OCR 실행',exact:true}).click();
    await page.getByText('OCR 인식 텍스트가 포함되어 있습니다. 근거를 원본 PDF와 대조하세요.').waitFor();
    await page.getByRole('button',{name:/문단 \d+ PDF 대조/}).first().click();
    const comparison=page.getByRole('region',{name:'OCR 날짜·금액 원본 대조'});
    const image=comparison.getByRole('img',{name:/PDF 원문 문단/});
    await image.waitFor();
    await image.evaluate(element=>element.decode());
    const rawOcr=await comparison.locator('.numeric-text').first().innerText();
    await page.getByRole('button',{name:'OCR 보정 기록',exact:true}).first().click();
    const editor=page.getByLabel('보정 텍스트',{exact:true});
    const known='가상 수급인은 2030-02-03까지 120,000원을 납부한다.';
    await editor.fill(await editor.inputValue()===known?known.replace('계약 서류','계약  서류'):known);
    await page.getByLabel('원본 대조 사유').fill('가상 스캔의 육안 대조');
    await page.getByRole('button',{name:'보정 저장',exact:true}).click();
    await page.getByText('OCR 보정 이력 1건').waitFor();
    await comparison.getByRole('heading',{name:'최근 보정 1'}).waitFor();
    assert.equal(await comparison.locator('.numeric-text').first().innerText(),rawOcr);
    assert.deepEqual(await comparison.locator('.numeric-text').last().locator('mark').allTextContents(),
      ['2030-02-03','120,000원']);
    await comparison.getByText('OCR 인식 결과와 숫자 표현이 다릅니다. PDF 원본을 확인하세요.').waitFor();
    await page.getByLabel('현재 문서 버전에서 찾기').fill('120,000원');
    await page.getByRole('button',{name:'원문 찾기',exact:true}).click();
    await page.getByText('1 / 1 문단 · 문단 1',{exact:true}).waitFor();
    await editor.fill(known.replace('120,000','125,000'));
    await page.getByLabel('원본 대조 사유').fill('가상 보정 이력 구분');
    await page.getByRole('button',{name:'보정 저장',exact:true}).click();
    await comparison.getByRole('heading',{name:'최근 보정 2'}).waitFor();
    await page.getByText('OCR 보정 이력 2건',{exact:true}).click();
    await page.getByRole('button',{name:'보정 1 근거 선택',exact:true}).click();
    await comparison.getByRole('heading',{name:'근거로 선택한 보정 1'}).waitFor();
    await comparison.getByRole('heading',{name:'최근 보정 2'}).waitFor();
    console.log('PASS: Korean OCR and separate correction history.');
  }
  if(process.env.TEST_REAL_ANALYSIS==='1') {
    await page.getByRole('button',{name:'계약',exact:true}).click();
    if(await page.getByRole('button',{name:'← 계약 목록'}).isVisible()) await page.getByRole('button',{name:'← 계약 목록'}).click();
    await page.getByLabel('계약명',{exact:true}).fill('가상 실제 모델 검토');
    await page.getByLabel('원문 파일').setInputFiles({
      name:'rag-example.txt',mimeType:'text/plain',buffer:Buffer.from('가상의 운영자는 2035-01-09까지 목록을 제출한다.')
    });
    await page.getByRole('button',{name:'계약 등록',exact:true}).click();
    await page.getByRole('button',{name:'모델 분석',exact:true}).click();
    await page.getByText('분석 요청을 등록했습니다.').waitFor();
    const candidate=page.getByRole('button',{name:/목록을 제출한다 후보/});
    await candidate.waitFor({timeout:90000});
    await candidate.click();
    assert.equal(await page.getByLabel('고정일',{exact:true}).inputValue(),'2035-01-09');
    await page.getByLabel('검토 메모').fill('합성 자료 원문 확인');
    await page.getByRole('button',{name:'승인',exact:true}).click();
    await page.getByRole('button',{name:'분석 검토 마치기'}).click();
    await page.getByText('모델 후보 검토를 마쳤습니다.').waitFor();
    await page.getByLabel('질문',{exact:true}).fill('목록 제출 날짜는?');
    await page.getByRole('button',{name:'근거 조회'}).click();
    await page.locator('blockquote').getByText('2035-01-09까지').waitFor({timeout:30000});
    await page.getByText('원문 인용 후보 · 적용 여부 확인 필요',{exact:true}).waitFor();
    console.log('PASS: background real-model inference, suggested deadline, durable approval, and verified RAG citation.');
  }
  await page.getByRole('button',{name:'검토 대기',exact:true}).click();
  await page.getByLabel('검토 유형').selectOption('deadline');
  await page.getByLabel('검토 항목 검색').fill('은하 검수');
  await page.getByRole('button',{name:/은하 검수.*선행 사건 발생일 확인/}).waitFor();
  await page.getByLabel('검토 유형').selectOption('qualifier');
  await page.getByLabel('검토 항목 검색').fill('나무 보관');
  await page.getByText('검토 항목 1건',{exact:true}).waitFor();
  await page.getByRole('button',{name:/나무 보관.*예외 원문 대조/}).click();
  await page.getByRole('button',{name:'기한 계산 미리보기',exact:true}).click();
  await page.getByText(/예상 기한 미정 · 예외 적용 여부 확인 필요/).waitFor();
  await page.getByLabel('예외 적용 여부').selectOption('applies');
  await page.getByRole('button',{name:'의무 저장',exact:true}).click();
  await page.getByText('의무를 저장했습니다.',{exact:true}).waitFor();
  await page.getByLabel('검토 메모').fill('가상 보존 명령 예외 확인');
  const approveException = page.getByRole('button',{name:'승인',exact:true});
  assert.equal(await approveException.isDisabled(),true);
  await page.getByLabel('인용 원문에서 조건·예외의 적용 여부를 확인했습니다.').check();
  await approveException.click();
  await page.getByText(/조건·예외 원문 확인/).waitFor();
  await page.getByText(/예외로 일정 제외 · 예외 적용으로 일정 미등록/).waitFor();
  await page.getByLabel('질문',{exact:true}).fill('예외로 일정에서 제외된 의무는?');
  await page.getByRole('button',{name:'근거 조회'}).click();
  await page.getByText('승인 기록에서 조회했습니다.',{exact:true}).waitFor();
  await page.getByRole('button',{name:'← 계약 목록'}).click();
  await page.getByLabel('계약명',{exact:true}).fill('가상 조항 연결');
  await page.getByLabel('원문 파일').setInputFiles({name:'linked.txt',mimeType:'text/plain',buffer:Buffer.from(
    '제4조 (지급) 구매자는 2032-02-29까지 지급한다.\n제9조 (면제) 제4조에도 불구하고 면제 대상은 제외한다.'
  )});
  await page.getByRole('button',{name:'계약 등록',exact:true}).click();
  await page.getByLabel('현재 문서 버전에서 찾기').fill(' 제4조 ');
  await page.getByRole('button',{name:'원문 찾기',exact:true}).click();
  await page.getByText('1 / 2 문단 · 문단 1',{exact:true}).waitFor();
  await page.getByRole('button',{name:'다음 결과',exact:true}).click();
  await page.getByText('2 / 2 문단 · 문단 2',{exact:true}).waitFor();
  await page.locator('#block-1').getByRole('button',{name:'근거 선택',exact:true}).click();
  await page.getByLabel('계약상 의무 주체').fill('구매자');
  await page.getByLabel('의무 행위').fill('가상 지급');
  await page.getByRole('button',{name:'의무 저장'}).click();
  await page.getByRole('button',{name:'문단 2 원문 보기'}).click();
  assert.match(await page.locator('#block-2').getAttribute('class'),/highlight/);
  await page.getByRole('button',{name:'문단 2 근거 추가'}).click();
  await page.getByText('수정한 의무를 저장한 뒤 승인할 수 있습니다.').waitFor();
  await page.getByRole('button',{name:'의무 저장'}).click();
  await page.getByRole('button',{name:/문단 2 · 제9조/}).waitFor();
  await page.getByLabel('검토 메모').fill('제9조 적용 여부를 대조함');
  await page.getByLabel('인용 원문에서 조건·예외의 적용 여부를 확인했습니다.').check();
  await page.getByRole('button',{name:'승인',exact:true}).click();
  await page.getByText(/조건·예외 원문 확인/).waitFor();
  console.log('PASS: linked an exception from a different article and audited the approval.');
  await page.getByRole('button',{name:'← 계약 목록'}).click();
  await page.getByLabel('계약명',{exact:true}).fill('가상 암시 조건 검토');
  await page.getByLabel('원문 파일').setInputFiles({name:'implicit.txt',mimeType:'text/plain',buffer:Buffer.from(
    '제3조 (정산) 구매자는 2032-02-29까지 대금을 지급한다.\n'+
    '제9조 (지급 보류) 구매자는 검수 미완료 시 대금 지급을 보류한다.\n'+
    '제12조 (다른 당사자) 공급자는 검수 미완료 시 대금 지급을 보류한다.'
  )});
  await page.getByRole('button',{name:'계약 등록',exact:true}).click();
  await page.locator('#block-1').getByRole('button',{name:'근거 선택',exact:true}).click();
  await page.getByLabel('계약상 의무 주체').fill('구매자');
  await page.getByLabel('의무 행위').fill('대금 지급 검토');
  await page.getByRole('button',{name:'의무 저장',exact:true}).click();
  const implicitCandidates=page.getByRole('region',{name:'연결할 조건·예외 후보'});
  await implicitCandidates.getByText(/명시적 참조 없음.*같은 당사자/).waitFor();
  assert.equal(await implicitCandidates.getByRole('button',{name:'문단 3 근거 추가'}).count(),0);
  assert.equal(await page.getByLabel('조건',{exact:true}).inputValue(),'');
  assert.equal(await page.getByRole('button',{name:'승인',exact:true}).isDisabled(),true);
  if(process.env.TEST_CLAUSE_SCREENSHOT) await implicitCandidates.screenshot({path:process.env.TEST_CLAUSE_SCREENSHOT});
  await page.getByLabel('검토 메모').fill('후보 적용 여부를 대조했고 이번에는 근거에 연결하지 않음');
  await page.getByLabel('인용 원문에서 조건·예외의 적용 여부를 확인했습니다.').check();
  await page.getByRole('button',{name:'승인',exact:true}).click();
  await page.locator('.history').getByText(/문단 2 · 명시적 참조 없음.*같은 당사자/).waitFor();
  await implicitCandidates.getByRole('button',{name:'문단 2 원문 보기'}).click();
  assert.match(await page.locator('#block-2').getAttribute('class'),/highlight/);
  await implicitCandidates.getByRole('button',{name:'문단 2 근거 추가'}).click();
  await page.getByRole('button',{name:'의무 저장',exact:true}).click();
  await page.getByRole('button',{name:/문단 2 · 제9조/}).waitFor();
  assert.equal(await page.getByLabel('조건',{exact:true}).inputValue(),'');
  await page.getByLabel('검토 메모').fill('명시적 참조 없는 지급 보류 문단을 원문과 대조함');
  await page.getByLabel('인용 원문에서 조건·예외의 적용 여부를 확인했습니다.').check();
  await page.getByRole('button',{name:'승인',exact:true}).click();
  await page.getByText(/조건·예외 원문 확인/).first().waitFor();
  console.log('PASS: reviewed an implicit condition candidate, excluded another actor, audited an unlinked candidate reason, manually linked evidence, and approved.');
  await page.getByRole('button',{name:'로그아웃',exact:true}).click();
  await page.getByLabel('계정').fill('viewer');
  await page.getByLabel('비밀번호').fill('Demo-Contract-2026!');
  await page.getByRole('button',{name:'로그인',exact:true}).click();
  await page.getByRole('button',{name:/유리별 공급/}).waitFor();
  assert.equal(await page.getByRole('button',{name:/가상 브라우저 지급 계약/}).count(),0);
  assert.equal(await page.getByRole('heading',{name:'계약 원문'}).count(),0);
  console.log('PASS: register, cite exact excerpt, edit, approve, view calendar, complete, replace a version, attach and download recurrence evidence, create a business calendar.');
} finally {
  await browser.close();
}
