import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './styles.css';

type Account = {token:string; name:string; role:string};
type Info = {title:string; counterparty:string; start:string|null; end:string|null; assignee:string};
type Summary = {id:number; info:Info; pending:number; next_due:string|null};
type Block = {id:number; page:number|null; text:string; box:number[]|null};
type Ref = {id:number; quote:string; page?:number|null; start?:number};
type Rule = {kind:string; date?:string; local_time?:string; event?:string; days?:number; inclusive?:boolean; unit?:string; adjust?:string; start?:string; count?:number; short_month?:string};
type Draft = {party:string; beneficiary:string; action:string; condition:string; condition_confirmed?:boolean; exception:string; target:string; deadline_text:string; assignee:string; reason:string; rule:Rule; events:Record<string,string>; holidays:string[]; refs:Ref[]; previous_id:number|null; source?:string};
type Item = {id:number; revision:number; state:string; progress:string; data:Draft; schedule:{dates?:string[]; local_time?:string|null; explanation?:string; calendar?:{version:string}}; history:{at:string; by:string; action:string; note:string; evidence:string; schedule_before?:string[]; schedule_proposed?:string[]}[]};
type Version = {id:number; number:number; filename:string; state:string; blocks:Block[]; obligations:Item[]; job:{state:string; details:{error?:string}}|null};
type Contract = Summary & {versions:Version[]};
type Entry = {id:number; title:string; action:string; assignee:string; status:string; date:string|null; local_time:string|null; explanation:string; progress:string; version:number; contract_id:number; version_id:number};
type Settings = {provider:string|null; external:boolean; ready:boolean};
type Answer = {answer:string; refs?:Block[]; items?:{date:string; action:string; refs:Ref[]}[]};
type Member = {id:number; name:string; role:string};
type Api = <T>(path:string, init?:RequestInit)=>Promise<T>;
type Activity = {analyses:{id:number; title:string; version:number; state:string; model:string; error:string}[];evaluation:{count:number;base:number;lora:number}|null;calendar:{version:string}};
const empty = ():Draft => ({party:'',beneficiary:'',action:'',condition:'',exception:'',target:'',deadline_text:'',assignee:'',reason:'',rule:{kind:'unknown'},events:{},holidays:[],refs:[],previous_id:null});
const write = (method:string, value:unknown):RequestInit => ({method,headers:{'Content-Type':'application/json'},body:JSON.stringify(value)});
const states:Record<string,string> = {candidate:'후보',review:'검토 중',approved:'승인',rejected:'기각',todo:'미착수',doing:'진행 중',done:'완료',hold:'보류',running:'분석 중',waiting:'검토 대기',finished:'검토 완료',failed:'실패'};
const seoul = () => new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
function Field({label,value,set,type='text',required=false}:{label:string;value:string;set:(value:string)=>void;type?:string;required?:boolean}) {
  return <label>{label}<input type={type} value={value} required={required} onChange={e=>set(e.target.value)}/></label>;
}
function App() {
  const [account,setAccount]=useState<Account|null>(null);
  const [tab,setTab]=useState('contracts');
  const [list,setList]=useState<Summary[]>([]);
  const [agenda,setAgenda]=useState<Entry[]>([]);
  const [contract,setContract]=useState<Contract|null>(null);
  const [selected,setSelected]=useState<number|null>(null);
  const [item,setItem]=useState<Item|null>(null);
  const [draft,setDraft]=useState<Draft>(empty);
  const [highlight,setHighlight]=useState<number|null>(null);
  const [settings,setSettings]=useState<Settings|null>(null);
  const [consent,setConsent]=useState(false);
  const [question,setQuestion]=useState('');
  const [answer,setAnswer]=useState<Answer|null>(null);
  const [notice,setNotice]=useState('');
  const [error,setError]=useState('');
  const [busy,setBusy]=useState(false);
  const [query,setQuery]=useState('');
  const [month,setMonth]=useState(seoul().slice(0,7));
  const [view,setView]=useState('table');
  const [filter,setFilter]=useState('');
  const [note,setNote]=useState('');
  const [evidence,setEvidence]=useState('');
  const [progress,setProgress]=useState('doing');
  const [name,setName]=useState('');
  const [password,setPassword]=useState('');
  const version=contract?.versions.find(v=>v.id===selected);
  const canReview=account?.role==='admin'||account?.role==='reviewer';
  const canRecord=canReview||(account?.role==='assignee'&&item?.data.assignee===account.name);

  function clearSession() {
    setAccount(null);setContract(null);setSelected(null);setList([]);setAgenda([]);
    setTab('contracts');setConsent(false);setAnswer(null);setQuestion('');setSettings(null);pick(null);
  }
  async function api<T>(path:string, init:RequestInit={}, current=account) {
    const headers=new Headers(init.headers);
    if(current) headers.set('Authorization','Bearer '+current.token);
    const response=await fetch('/api'+path,{...init,headers});
    if(!response.ok) {
      const data=await response.json();
      if(response.status===401 && current) clearSession();
      throw new Error(typeof data.detail==='string'?data.detail:'필수 입력 값과 형식을 확인하세요.');
    }
    return response.json() as Promise<T>;
  }
  async function act(fn:()=>Promise<void>, message='') {
    setBusy(true); setError(''); setNotice('');
    try {await fn(); setNotice(message);} catch(e) {setError(String((e as Error).message));} finally {setBusy(false);}
  }
  function pick(value:Item|null) {
    setItem(value); setDraft(value?structuredClone(value.data):empty()); setNote(''); setEvidence('');
    setProgress(value?.progress==='done'?'doing':value?.progress==='doing'?'done':'doing');
    const first=value?.data.refs[0];
    if(first) jump(first.id); else setHighlight(null);
  }
  function jump(id:number) {
    setHighlight(id);
    requestAnimationFrame(()=>document.getElementById('block-'+id)?.scrollIntoView({block:'nearest'}));
  }
  async function load(id:number, versionId?:number, itemId?:number) {
    const result=await api<Contract>('/contracts/'+id);
    const current=result.versions.find(v=>v.id===versionId)??result.versions[0];
    setContract(result); setSelected(current?.id??null); setTab('contracts');
    pick(current?.obligations.find(o=>o.id===itemId)??null);
  }
  async function refresh(current=account) {
    const [contracts, entries, options]=await Promise.all([api<Summary[]>('/contracts',{},current),api<Entry[]>('/agenda',{},current),api<Settings>('/ai/settings',{},current)]);
    setList(contracts); setAgenda(entries); setSettings(options);
  }
  useEffect(()=>{if(account) void act(()=>refresh(account));},[account]);
  async function download(path:string, filename:string) {
    const response=await fetch('/api'+path,{headers:{Authorization:'Bearer '+account?.token}});
    if(!response.ok) throw new Error('파일을 내려받을 수 없습니다.');
    const url=URL.createObjectURL(await response.blob());
    const link=document.createElement('a'); link.href=url; link.download=filename; link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  function textField(label:string,key:keyof Pick<Draft,'party'|'beneficiary'|'action'|'condition'|'exception'|'target'|'deadline_text'|'assignee'|'reason'>) {
    return <Field label={label} value={draft[key]} required={key==='action'} set={value=>setDraft(d=>({...d,[key]:value}))}/>;
  }
  function rule(key:string,value:string|number|boolean|undefined) {
    setDraft(d=>({...d,rule:{...d.rule,[key]:value}}));
  }
  const visible=agenda.filter(a=>(!filter||a.status===filter)&&
    (view==='table'||!!a.date?.startsWith(month)));
  const [year,mon]=month.split('-').map(Number);
  const days=month ? new Date(year,mon,0).getDate() : 0;
  const offset=month ? (new Date(year,mon-1,1).getDay()+6)%7 : 0;
  return <>
    <header><div className="brand"><span className="mark" aria-hidden="true">▤</span> 계약 의무 관리</div>
      {account&&<><nav aria-label="주 메뉴">{[['contracts','계약'],['agenda','일정'],['review','검토 대기'],['settings','설정']].map(([key,label])=>
        <button key={key} className={tab===key?'active':''} onClick={()=>setTab(key)}>{label}</button>)}</nav>
        <div className="account">{account.name} <button className="ghost" onClick={()=>act(async()=>{await api('/logout',{method:'POST'});clearSession();})}>로그아웃</button></div></>}
    </header>
    <main aria-busy={busy}>
      {error&&<p className="alert" role="alert">{error}</p>}
      {notice&&<p className="notice" role="status">{notice}</p>}
      {busy&&<p className="notice" role="status">처리 중입니다…</p>}
      {!account?<section className="signin card"><h1>로그인</h1><form onSubmit={e=>{e.preventDefault();void act(async()=>{const value=await api<Account>('/login',write('POST',{name,password}),null);setPassword('');setAccount(value);});}}>
        <Field label="계정" value={name} set={setName} required/><Field label="비밀번호" type="password" value={password} set={setPassword} required/>
        <button className="primary" disabled={busy}>로그인</button></form></section>
      :<fieldset className="workspace" disabled={busy}>
      {tab==='settings'&&<section className="card"><h1>모델 설정</h1>
        <p>{settings?.ready?settings.provider+' 연결 설정됨':'모델 연결 설정 필요'}</p>
        <p>외부 모델은 전송 동의를 확인한 뒤 실행합니다.</p>
        {account.role==='admin'&&<Admin api={api} contracts={list} act={act}/>}
      </section>}
      {tab==='review'&&<section className="card"><h1>검토 대기함</h1>
        {list.filter(c=>c.pending).map(c=><button className="contract-row" key={c.id} onClick={()=>act(async()=>{
          const detail=await api<Contract>('/contracts/'+c.id);
          const pending=detail.versions.find(v=>v.obligations.some(o=>['candidate','review'].includes(o.state)));
          await load(c.id,pending?.id,pending?.obligations.find(o=>['candidate','review'].includes(o.state))?.id);
        })}>{c.info.title} · {c.pending}건</button>)}
        {!list.some(c=>c.pending)&&<p>검토할 의무가 없습니다.</p>}
      </section>}
      {tab==='agenda'&&<section className="card"><div className="bar"><h1>업무 일정</h1><button onClick={()=>act(()=>download('/agenda.ics','obligations.ics'))}>일정 내보내기</button></div>
        {agenda.some(a=>a.progress!=='done'&&['기한 초과','오늘 마감','7일 이내'].includes(a.status))&&
          <p className="notice">기한 알림 · {['기한 초과','오늘 마감','7일 이내'].map(status=>status+' '+agenda.filter(a=>a.status===status).length+'건').join(' · ')}</p>}
        <div className="bar filters"><label>보기<select value={view} onChange={e=>setView(e.target.value)}><option value="table">표</option><option value="month">월간 달력</option></select></label>
        {view==='month'&&<Field label="조회 월" type="month" value={month} set={setMonth}/>}
        <label>기한 상태<select value={filter} onChange={e=>setFilter(e.target.value)}><option value="">전체</option>{['확정일','기한 초과','오늘 마감','7일 이내','기한 미정'].map(s=><option key={s}>{s}</option>)}</select></label></div>
        {view==='month'?<><div className="calendar">{['월','화','수','목','금','토','일'].map(d=><strong key={d}>{d}</strong>)}
          {Array.from({length:offset},(_,i)=><div key={'spacer'+i}/>)}
          {Array.from({length:days},(_,i)=><div key={i}><b>{i+1}</b>{visible.filter(a=>Number(a.date?.slice(-2))===i+1).map(a=><span key={a.id}>{a.action}</span>)}</div>)}</div>
          {agenda.some(a=>!a.date)&&<p>기한 미정 {agenda.filter(a=>!a.date).length}건은 표에서 확인할 수 있습니다.</p>}</>
          :<div className="scroll"><table><thead><tr><th>기한</th><th>계약</th><th>의무</th><th>담당자</th><th>상태</th><th>계산 근거</th></tr></thead><tbody>{visible.map(a=><tr key={a.id+'-'+a.date}><td>{a.date??'미정'}{a.local_time&&' '+a.local_time}</td><td>{a.title} · v{a.version}</td><td><button onClick={()=>act(()=>load(a.contract_id,a.version_id,a.id))}>{a.action}</button></td><td>{a.assignee||'미배정'}</td><td>{a.status} · {states[a.progress]}</td><td>{a.explanation}</td></tr>)}</tbody></table>
          {!visible.length&&<p>표시할 승인 의무가 없습니다.</p>}</div>}
      </section>}
      {tab==='contracts'&&!contract&&<div className="landing"><section className="card"><h1>계약 목록</h1><Field label="계약명 또는 상대방 검색" value={query} set={setQuery}/>
        {list.filter(c=>(c.info.title+' '+c.info.counterparty).toLowerCase().includes(query.toLowerCase())).map(c=><button className="contract-row" key={c.id} onClick={()=>act(()=>load(c.id))}><strong>{c.info.title}</strong><span>{c.info.counterparty||'상대방 미입력'} · {c.info.start??'시작 미정'} ~ {c.info.end??'종료 미정'}</span><span>검토 대기 {c.pending}건{c.next_due&&' · 다음 기한 '+c.next_due}</span></button>)}
        {!list.length&&<p>등록된 계약이 없습니다.</p>}</section>
        {canReview&&<section className="card"><h2>계약 등록</h2><form onSubmit={e=>{
          e.preventDefault();const form=new FormData(e.currentTarget);
          const info=Object.fromEntries(['title','counterparty','start','end','assignee'].map(key=>[key,form.get(key)||(['start','end'].includes(key)?null:'')]));
          const upload=new FormData();upload.append('info',JSON.stringify(info));upload.append('file',form.get('file') as File);
          void act(async()=>{const result=await api<{id:number;version:number}>('/contracts',{method:'POST',body:upload});await refresh();await load(result.id,result.version);},'계약을 등록했습니다.');
        }}>
          <label>계약명<input name="title" required maxLength={150}/></label><label>상대방<input name="counterparty"/></label>
          <div className="pair"><label>시작일<input name="start" type="date"/></label><label>종료일<input name="end" type="date"/></label></div>
          <label>내부 담당자<input name="assignee"/></label><label>원문 파일<input name="file" type="file" accept=".txt,.pdf,.docx" required/></label>
          <button className="primary">계약 등록</button>
        </form></section>}</div>}
      {tab==='contracts'&&contract&&version&&<>
        <div className="bar titlebar"><div><button className="ghost" onClick={()=>{setContract(null);setAnswer(null);}}>← 계약 목록</button><h1>{contract.info.title}</h1></div>
          <label>문서 버전<select value={version.id} onChange={e=>{setSelected(Number(e.target.value));pick(null);setAnswer(null);}}>
            {contract.versions.map(v=><option value={v.id} key={v.id}>v{v.number} · {v.filename}</option>)}</select></label></div>
        <div className="desk">
        <section className="card"><div className="bar"><h2>계약 원문</h2><button onClick={()=>act(()=>download('/versions/'+version.id+'/original',version.filename))}>원본 받기</button></div>
          {version.state==='ocr_required'&&<p className="alert">텍스트가 없는 페이지가 있습니다. OCR 확인이 필요합니다.</p>}
          {version.state==='parsed_ocr'&&<p className="notice">OCR 인식 사본입니다. 근거를 원본 PDF와 대조하세요.</p>}
          <div className="source">{version.blocks.map(b=><article key={b.id} id={'block-'+b.id} className={highlight===b.id?'highlight':''}>
            <div className="bar"><small>{b.page&&b.page+'쪽 · '}문단 {b.id}</small>{canReview&&<button type="button" aria-pressed={draft.refs.some(r=>r.id===b.id)} onClick={()=>{setHighlight(b.id);setDraft(d=>({...d,refs:d.refs.some(r=>r.id===b.id)?d.refs.filter(r=>r.id!==b.id):[...d.refs,{id:b.id,quote:b.text}]}));}}>근거 {draft.refs.some(r=>r.id===b.id)?'제외':'선택'}</button>}</div>
            <p>{b.text}</p></article>)}</div>
          {highlight&&version.blocks.some(b=>b.id===highlight&&b.box)&&<Region version={version.id} block={highlight} token={account.token}/>}
        </section>
        <section className="card"><div className="bar"><h2>의무 검토</h2>{canReview&&<button onClick={()=>pick(null)}>새 의무</button>}</div>
          {version.obligations.map(o=><button className={'contract-row '+(item?.id===o.id?'selected':'')} key={o.id} onClick={()=>pick(o)}><strong>{o.data.action}</strong><span>{states[o.state]} · {states[o.progress]}{o.data.source==='demo'?' · 샘플 분석':''}</span></button>)}
          {!version.obligations.length&&<p>원문에서 근거를 선택해 의무를 등록하세요.</p>}
          {(canReview||item)&&<form className="editor" onSubmit={e=>{e.preventDefault();void act(async()=>{
            const payload={...draft,...(item?{revision:item.revision}:{})};
            const result=await api<{id:number}>(item?'/obligations/'+item.id:'/versions/'+version.id+'/obligations',write(item?'PUT':'POST',payload));
            await refresh();await load(contract.id,version.id,result.id);
          },'의무를 저장했습니다.');}}>
            <h3>{item?'의무 상세':'수동 의무 등록'}</h3>
            <fieldset disabled={!canReview||item?.progress==='done'}>
            <div className="pair">{textField('계약상 의무 주체','party')}{textField('수혜 당사자','beneficiary')}{textField('의무 행위','action')}{textField('대상','target')}{textField('내부 담당자','assignee')}{textField('조건','condition')}{textField('예외','exception')}{textField('기한 원문','deadline_text')}</div>
            {draft.condition.trim()&&<label className="check"><input type="checkbox" checked={!!draft.condition_confirmed}
              onChange={e=>setDraft(d=>({...d,condition_confirmed:e.target.checked}))}/>기한 계산에 필요한 조건 충족을 확인했습니다.</label>}
            <label>기한 유형<select value={draft.rule.kind} onChange={e=>setDraft(d=>({...d,rule:{kind:e.target.value}}))}>
              <option value="unknown">미정</option><option value="fixed">고정일</option><option value="relative">사건 상대일</option><option value="monthly">매월 반복</option>
            </select></label>
            {draft.rule.kind==='fixed'&&<div className="pair"><Field label="고정일" type="date" value={draft.rule.date??''} set={s=>rule('date',s||undefined)}/>
              <Field label="명시된 시각 (서울)" type="time" value={draft.rule.local_time??''} set={s=>rule('local_time',s||undefined)}/></div>}
            {draft.rule.kind==='relative'&&<div className="pair">
              <Field label="기준 사건" value={draft.rule.event??''} set={s=>rule('event',s)}/>
              <Field label="발생일" type="date" value={draft.events[draft.rule.event??'']??''} set={s=>setDraft(d=>({...d,events:s&&d.rule.event?{[d.rule.event]:s}:{}}))}/>
              <Field label="일수" type="number" value={String(draft.rule.days??'')} set={s=>rule('days',s?Number(s):undefined)}/>
              <label>초일<select value={String(draft.rule.inclusive??'')} onChange={e=>rule('inclusive',e.target.value===''?undefined:e.target.value==='true')}><option value="">확인 필요</option><option value="true">포함</option><option value="false">제외</option></select></label>
              <label>일수 종류<select value={draft.rule.unit??''} onChange={e=>rule('unit',e.target.value||undefined)}><option value="">확인 필요</option><option value="calendar">달력일</option><option value="business">사용자 달력 영업일</option></select></label>
              <label>휴일 조정<select value={draft.rule.adjust??''} onChange={e=>rule('adjust',e.target.value||undefined)}><option value="">확인 필요</option><option value="none">없음</option><option value="next">다음 영업일</option><option value="previous">이전 영업일</option></select></label>
              <HolidayField value={draft.holidays} set={holidays=>setDraft(d=>({...d,holidays}))}/>
            </div>}
            {draft.rule.kind==='monthly'&&<div className="pair">
              <Field label="반복 시작일" type="date" value={draft.rule.start??''} set={s=>rule('start',s||undefined)}/>
              <Field label="반복 횟수" type="number" value={String(draft.rule.count??'')} set={s=>rule('count',s?Number(s):undefined)}/>
              <label>짧은 달<select value={draft.rule.short_month??''} onChange={e=>rule('short_month',e.target.value||undefined)}><option value="">확인 필요</option><option value="last">월말</option><option value="skip">건너뛰기</option></select></label></div>}
            {contract.versions.some(v=>v.number<version.number)&&<label>이전 승인 의무<select value={draft.previous_id??''} onChange={e=>setDraft(d=>({...d,previous_id:e.target.value?Number(e.target.value):null}))}><option value="">연결하지 않음</option>{contract.versions.filter(v=>v.number<version.number).flatMap(v=>v.obligations.filter(o=>o.state==='approved').map(o=><option key={o.id} value={o.id}>v{v.number} · {o.data.action}</option>))}</select></label>}
            {textField('확인 사유','reason')}
            </fieldset>
            <div className="refs">{draft.refs.map(r=><button type="button" key={r.id} onClick={()=>jump(r.id)}>문단 {r.id} · {r.quote}</button>)}</div>
            {canReview&&item?.progress!=='done'&&<button className="primary">의무 저장</button>}
          </form>}
          {item&&<><div className="status"><strong>{states[item.state]} · {states[item.progress]}</strong>
            {item.schedule.explanation&&<p>{item.schedule.dates?.join(', ')||'기한 미정'}{item.schedule.local_time&&' '+item.schedule.local_time+' 서울'} · {item.schedule.explanation} · {item.schedule.calendar?.version}</p>}</div>
          {canReview&&item.progress!=='done'&&<section className="actions"><Field label="검토 메모" value={note} set={setNote}/>
            <div className="buttons">{['review','approved','rejected'].filter(s=>s!==item.state).map(s=><button key={s} disabled={!note.trim()} onClick={()=>act(async()=>{
              await api('/obligations/'+item.id+'/review',write('POST',{revision:item.revision,state:s,note}));await refresh();await load(contract.id,version.id,item.id);
            },'검토 상태를 저장했습니다.')}>{states[s]}</button>)}</div></section>}
          {item.state==='approved'&&canRecord&&<form className="actions" onSubmit={e=>{e.preventDefault();void act(async()=>{
            await api('/obligations/'+item.id+'/progress',write('POST',{revision:item.revision,state:progress,note,evidence}));await refresh();await load(contract.id,version.id,item.id);
          },'이행 기록을 저장했습니다.');}}>
            <h3>이행 기록</h3><label>이행 상태<select value={progress} onChange={e=>setProgress(e.target.value)}>{['todo','doing','done','hold'].map(s=><option value={s} key={s}>{states[s]}</option>)}</select></label>
            <Field label="이행 메모" value={note} set={setNote} required/>
            <Field label="완료 증빙 번호 또는 링크" value={evidence} set={setEvidence} required={progress==='done'}/>
            <button>이행 저장</button>
          </form>}
          <h3>변경 이력</h3><ul className="history">{item.history.map((h,i)=><li key={i}>{new Date(h.at).toLocaleString('ko-KR',{timeZone:'Asia/Seoul'})} · {h.by} · {states[h.action]??h.action}{h.note&&' · '+h.note}{h.evidence&&' · 증빙 '+h.evidence}
            {h.schedule_before&&h.schedule_proposed&&(' · 변경 전 '+(h.schedule_before.join(', ')||'미정')+' → 변경안 '+(h.schedule_proposed.join(', ')||'미정'))}</li>)}</ul></>}
        </section></div>
        <div className="desk supplementary"><section className="card"><h2>문서 버전 비교</h2>
          {contract.versions.length<2?<p>비교할 이전 문서가 없습니다.</p>:<VersionDiff previous={contract.versions.find(v=>v.number===version.number-1)} current={version}/>}
          {canReview&&<form onSubmit={e=>{e.preventDefault();const body=new FormData(e.currentTarget);void act(async()=>{const v=await api<{version:number}>('/contracts/'+contract.id+'/versions',{method:'POST',body});await load(contract.id,v.version);},'문서 버전을 추가했습니다.');}}>
            <label>새 버전 파일<input name="file" type="file" accept=".txt,.pdf,.docx" required/></label>
            <label className="check"><input type="checkbox" name="ocr" value="true"/>별도 OCR 처리본</label><button>버전 추가</button></form>}
        </section><section className="card"><h2>분석과 근거 검색</h2>
          <p>{version.job?states[version.job.state]:settings?.ready?'분석을 시작할 수 있습니다.':'모델 연결 설정이 필요합니다.'}</p>
          {version.job?.state==='failed'&&<p className="alert">{version.job.details.error==='JSONDecodeError'?'모델이 읽을 수 있는 형식으로 답하지 못했습니다.':'모델 연결 또는 근거 검증에 실패했습니다.'}</p>}
          {settings?.external&&<label className="check"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/>OpenAI에 선택 버전 원문, 문단 위치 및 입력한 질문을 전송하는 데 동의합니다.</label>}
          <div className="buttons">{canReview&&settings?.ready&&!['waiting','finished'].includes(version.job?.state??'')&&<button onClick={()=>act(async()=>{
            try {await api('/versions/'+version.id+'/analyze',write('POST',{consent}));} finally {await load(contract.id,version.id);}
          },'분석 결과를 검토할 수 있습니다.')}>{version.job?.state==='failed'?'분석 재시도':'모델 분석'}</button>}
          {canReview&&version.job?.state==='waiting'&&<button onClick={()=>act(async()=>{
            await api('/versions/'+version.id+'/finish-review',{method:'POST'});await load(contract.id,version.id);
          },'모델 후보 검토를 마쳤습니다.')}>분석 검토 마치기</button>}</div>
          <form onSubmit={e=>{e.preventDefault();void act(async()=>{setAnswer(null);setAnswer(await api<Answer>('/versions/'+version.id+'/ask',write('POST',{text:question,consent})));});}}>
            <Field label="질문" value={question} set={setQuestion} required/><button>근거 조회</button></form>
          {answer&&<div className="refs"><p>{answer.answer}</p>{answer.refs?.map(r=><button key={r.id} onClick={()=>jump(r.id)}>문단 {r.id} · {r.text}</button>)}
            {answer.items?.map((i,index)=><div key={index}>{i.date} · {i.action} {i.refs.map(r=><button key={r.id} onClick={()=>jump(r.id)}>문단 {r.id}</button>)}</div>)}</div>}
        </section></div>
      </>}
      </fieldset>}
    </main>
  </>;
}
function Region({version,block,token}:{version:number;block:number;token:string}) {
  const [image,setImage]=useState<string|null>(null);
  const [failed,setFailed]=useState(false);
  useEffect(()=>{
    const abort=new AbortController();
    let url:string|undefined;
    setImage(null);setFailed(false);
    void fetch('/api/versions/'+version+'/regions/'+block,{headers:{Authorization:'Bearer '+token},signal:abort.signal})
      .then(response=>{if(!response.ok) throw new Error();return response.blob();})
      .then(blob=>{if(!abort.signal.aborted){url=URL.createObjectURL(blob);setImage(url);}})
      .catch(()=>{if(!abort.signal.aborted) setFailed(true);});
    return ()=>{abort.abort();if(url) URL.revokeObjectURL(url);};
  },[version,block,token]);
  return image?<img className="region" alt={'PDF 원문 문단 '+block+' 강조 영역'} src={image}/>:<p>{failed?'PDF 미리보기를 열 수 없습니다.':'PDF 영역을 불러오는 중입니다.'}</p>;
}
function Admin({api,contracts,act}:{api:Api;contracts:Summary[];act:(fn:()=>Promise<void>,message?:string)=>Promise<void>}) {
  const [accounts,setAccounts]=useState<Member[]>([]);
  const [contract,setContract]=useState('');
  const [access,setAccess]=useState<{owner:number;members:number[]}|null>(null);
  const [activity,setActivity]=useState<Activity|null>(null);
  const loadAccounts=async()=>setAccounts(await api<Member[]>('/admin/users'));
  const loadAccess=async(id:string)=>setAccess(id?await api<{owner:number;members:number[]}>('/admin/contracts/'+id+'/access'):null);
  useEffect(()=>{void act(async()=>{await Promise.all([loadAccounts(),api<Activity>('/admin/activity').then(setActivity)]);});},[]);
  return <section className="actions"><h2>사용자 및 계약 접근</h2>
    <form onSubmit={e=>{
      e.preventDefault(); const form=e.currentTarget;
      const data=Object.fromEntries(new FormData(form));
      void act(async()=>{await api('/admin/users',write('POST',data));form.reset();await loadAccounts();},'계정을 만들었습니다.');
    }}>
      <div className="pair"><label>새 계정명<input name="name" required/></label>
      <label>초기 비밀번호<input type="password" name="password" minLength={12} required/></label></div>
      <label>역할<select name="role"><option value="viewer">열람자</option><option value="assignee">담당자</option><option value="reviewer">검토자</option><option value="admin">관리자</option></select></label>
      <button>계정 추가</button>
    </form>
    <label>접근을 관리할 계약<select value={contract} onChange={e=>{const selection=e.target.value;setContract(selection);void act(()=>loadAccess(selection));}}>
      <option value="">계약 선택</option>{contracts.map(c=><option key={c.id} value={c.id}>{c.info.title}</option>)}
    </select></label>
    <ul>{accounts.map(member=><li key={member.id}>{member.name} · {({admin:'관리자',reviewer:'검토자',assignee:'담당자',viewer:'열람자'} as Record<string,string>)[member.role]}
      {access&&contract&&member.role!=='admin'&&member.id!==access.owner&&<button onClick={()=>act(async()=>{
        await api('/admin/contracts/'+contract+'/access/'+member.id,{method:access.members.includes(member.id)?'DELETE':'PUT'});
        await loadAccess(contract);
      },'접근 권한을 변경했습니다.')}>{access.members.includes(member.id)?'접근 철회':'접근 부여'}</button>}</li>)}</ul>
    {activity&&<><h2>달력과 분석 실행</h2><p>{activity.calendar.version} · 토·일 휴무. 지정 휴일은 의무 검토에서 관리합니다.</p>
      {activity.evaluation&&<p>합성 CPU 평가 {activity.evaluation.count}건 · 의무 추출 F1 기본 {activity.evaluation.base} · LoRA {activity.evaluation.lora}</p>}
      {activity.analyses.length===0?<p>분석 실행 기록이 없습니다.</p>:<ul>{activity.analyses.map(run=><li key={run.id}>{run.title} v{run.version} · {states[run.state]} · {run.model}</li>)}</ul>}</>}
  </section>;
}
function HolidayField({value,set}:{value:string[];set:(value:string[])=>void}) {
  const [day,setDay]=useState('');
  return <div><Field label="사용자 달력 휴일" type="date" value={day} set={setDay}/>
    <button type="button" disabled={!day||value.includes(day)} onClick={()=>{set([...value,day]);setDay('');}}>휴일 추가</button>
    {value.map(d=><button type="button" key={d} onClick={()=>set(value.filter(v=>v!==d))}>{d} 제거</button>)}</div>;
}
function VersionDiff({previous,current}:{previous?:Version;current:Version}) {
  if(!previous) return <p>직전 문서 버전이 없습니다.</p>;
  const priorTexts=new Set(previous.blocks.map(b=>b.text));
  const currentTexts=new Set(current.blocks.map(b=>b.text));
  const added=current.blocks.filter(b=>!priorTexts.has(b.text));
  const removed=previous.blocks.filter(b=>!currentTexts.has(b.text));
  const linked=new Set(current.obligations.map(o=>o.data.previous_id));
  const priorApproved=previous.obligations.filter(o=>o.state==='approved');
  const compare=(draft:Draft)=>[draft.action,draft.party,draft.condition,draft.deadline_text].filter(Boolean).join(' · ');
  return <><p>v{previous.number} → v{current.number} · 추가 문단 {added.length}개 · 제거 문단 {removed.length}개</p>
    <details><summary>변경 원문 확인</summary><ul>{added.map(b=><li key={'add'+b.id}>추가 · {b.text}</li>)}{removed.map(b=><li key={'remove'+b.id}>제거 · {b.text}</li>)}</ul></details>
    <ul>{current.obligations.filter(o=>o.state!=='rejected').map(o=>{
      const prior=priorApproved.find(item=>item.id===o.data.previous_id);
      return <li key={'current'+o.id}>{prior?'연결된 의무 · '+compare(prior.data)+' → '+compare(o.data):'추가 또는 연결 검토 · '+compare(o.data)}</li>;
    })}{priorApproved.filter(o=>!linked.has(o.id)).map(o=><li key={'prior'+o.id}>삭제 또는 연결 검토 · {compare(o.data)}</li>)}</ul></>;
}
createRoot(document.getElementById('root')!).render(<App/>);
