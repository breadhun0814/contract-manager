"""Predeclared development/confirmation for courteous time requests and separate timed duties."""


def cases(suite):
    if suite=='development':
        owner,obj,other,act,otheract,day,later='구매자','도입점검표','정산증명서','제출','보관','2331-03-12','2331-04-19'
        forms=('알려주시겠어요','알려 주실래요','말씀해 주시겠어요','확인해주시겠어요')
    elif suite=='confirmation':
        owner,obj,other,act,otheract,day,later='수탁자','안전감사표','거래확인서','발송','반환','2332-06-17','2332-07-23'
        forms=('알려주실 수 있나요','알려 주실 수 있을까요','말해주시겠어요','확인해 주실래요')
    else:raise ValueError(suite)
    raw=f'{owner}는 {day}까지 {obj}를 {act}한다.'
    rows=[]
    def add(name,source,question,positive):
        rows.append({'name':name,'source':source,'question':question,'expected_quote':day+'까지' if positive else '',
                     'expected_ref_ids':[1] if positive else [],'required_review_ids':[]})
    for i,form in enumerate(forms):
        question=f'{owner}의 {obj} 기한을 {form}?'
        for name,source,positive in [('positive',raw,True),
            ('other_object',raw.replace(obj,other),False),
            ('conditional',raw.replace('는 ', '는 검사가 끝난 경우 ',1),False),
            ('permission',raw.replace(act+'한다',act+'할 수 있다'),False)]:
            add(f'courtesy_{i}_{name}',source,question,positive)
    for i in range(4):
        def duty(noun,action):
            return (f'{owner}는 {later}까지 {noun}를 {action}한다.' if i==0 else
                    f'{later}까지 {owner}는 {noun}를 {action}한다.' if i==1 else
                    f'{owner}는 {noun}를 {later}까지 {action}한다.' if i==2 else
                    f'{owner}는 13일 이내에 {noun}를 {action}한다.')
        join=' ' if i%2==0 else '\n'
        question=f'{owner}의 {obj} {act} 기한은?'
        prefix='다만 설비 검사가 끝난 경우 '
        combinations=[('other_object',raw,prefix+duty(other,act),True),
                      ('other_action',raw,prefix+duty(obj,otheract),True),
                      ('same_duty',raw,prefix+duty(obj,act),False),
                      ('generic_reference',raw,prefix+duty('해당 서류',act),False),
                      ('related_condition',raw,f'다만 {obj} {act}이 지연된 경우 '+duty(other,otheract),False),
                      ('replacement',raw,'다만 이를 갈음하여 '+duty(other,otheract),False),
                      ('permission',raw.replace(act+'한다',act+'할 수 있다'),prefix+duty(other,act),False),
                      ('other_owner',raw.replace(owner,'운영자'),prefix+duty(other,act),False)]
        for name,base,condition,positive in combinations:
            add(f'timed_condition_{i}_{name}',base+join+condition,question,positive)
    return rows
