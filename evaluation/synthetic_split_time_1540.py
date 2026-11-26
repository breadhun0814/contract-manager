"""Separate predeclared development for spaced time-question grammar; no old rows reused."""


def cases(suite):
    if suite=='development':
        owner,obj,other,act,day='임차인','검수일정표','정산내역표','반환','2351-08-14'
        forms=('어떻게 되나요','어떻게 됩니까','어떻게 돼요','언제 인가요')
    elif suite=='confirmation':
        owner,obj,other,act,day='매도인','검증성적표','운송명세표','교부','2352-09-21'
        forms=('어떻게 되는가요','어떻게 되는지요','언제 일까요','언제 까지인가요')
    else:raise ValueError(suite)
    raw=f'{owner}는 {day}까지 {obj}를 {act}한다.'
    rows=[]
    for i,form in enumerate(forms):
        for name,source,positive in [('positive',raw,True),('other_object',raw.replace(obj,other),False),
                                   ('conditional',raw.replace('는 ','는 검사가 끝난 경우 ',1),False),
                                   ('permission',raw.replace(act+'한다',act+'할 수 있다'),False)]:
            rows.append({'name':f'{i}_{name}','source':source,'question':f'{owner}의 {obj} 기한은 {form}?',
                         'expected_quote':day+'까지' if positive else '',
                         'expected_ref_ids':[1] if positive else [],'required_review_ids':[]})
    return rows
