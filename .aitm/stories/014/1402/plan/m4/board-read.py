import subprocess,json,datetime
nums=[1402,1420,1421,1422,1428,1429,1431,1433,1435,1437,1399,1400,1445,1446,1447,1448,1449]
q='query {user(login:"kburson"){projectV2(number:24){id title closed fields(first:60){nodes{...on ProjectV2FieldCommon{name dataType}}}}} repository(owner:"kburson",name:"aitm"){'+''.join('i%d:issue(number:%d){state stateReason '%(i,i)+('subIssues(first:50){totalCount nodes{number state}} blockedBy(first:50){totalCount nodes{number state}} ' if i==1402 else '')+'''projectItems(first:20,includeArchived:true){nodes{isArchived project{id} fieldValues(first:60){pageInfo{hasNextPage} nodes{...on ProjectV2ItemFieldSingleSelectValue{name field{...on ProjectV2FieldCommon{name}}} ...on ProjectV2ItemFieldTextValue{text field{...on ProjectV2FieldCommon{name}}} ...on ProjectV2ItemFieldNumberValue{number field{...on ProjectV2FieldCommon{name}}}}}}}}''' for i in nums)+'}}'
r=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+q]))['data']
p=r['user']['projectV2']
print(datetime.datetime.now(datetime.timezone.utc),p['title'],p['closed'],[(x['name'],x['dataType']) for x in p['fields']['nodes'] if 'name' in x])
for i in nums:
 t=r['repository']['i'+str(i)]
 if i==1402:print(t['subIssues'],t['blockedBy'])
 v,=[v for v in t['projectItems']['nodes'] if v['project']['id']==p['id']]
 assert not v['fieldValues']['pageInfo']['hasNextPage']
 fields={x['field']['name']:x.get('name',x.get('number',x.get('text'))) for x in v['fieldValues']['nodes'] if x}
 print(i,t['state'],t['stateReason'],v['isArchived'],fields if i==1402 else (fields.get('Status'),fields.get('Disposition')))
