"""One fresh prompt per game. No grading labels, feedback or tools."""
from pathlib import Path
import hashlib,json,time
import llama_cpp as ll
base=Path(__file__).parent
model=Path.home()/'.cache/biomodels-pilot/qwen.gguf'
with model.open('rb') as f:
    digest=hashlib.file_digest(f,'sha256').hexdigest()
if digest!='6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e':raise ValueError('model changed')
games=json.loads((base/'games.json').read_text())
dest=base/'predictions.json'
answers=json.loads(dest.read_text()) if dest.exists() else {}
llm=ll.Llama(model_path=str(model),n_ctx=1024,n_threads=2,n_threads_batch=2,seed=41,verbose=False)
grammar=ll.LlamaGrammar.from_string('root ::= "Y" | "N"',verbose=False)
for row in games:
    key=row['id']
    if key in answers:continue
    rule=('Start with the target number of stones. Each turn remove 1 to 3 without overdrawing. Taking the last wins.'
          if row['game']=='take' else 'Start at zero. Each turn add 1 to 3 to a shared total. First to reach or exceed the target wins.')
    prompt=('Judge the claimed winner. A goes first. Players A and B alternate turns. '+rule+
            ' All moves are legal. Reply Y if the winner is correct or N if incorrect.\nTarget: '+str(row['target'])+
            '\nMoves: '+','.join(map(str,row['moves']))+'\nClaimed winner: '+row['winner'])
    start=time.monotonic()
    r=llm.create_chat_completion(messages=[dict(role='user',content=prompt)],temperature=0,grammar=grammar,max_tokens=5)
    answer=r['choices'][0]['message']['content']
    answers[key]=dict(answer=answer,tokens=r['usage']['total_tokens'],seconds=round(time.monotonic()-start,3))
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(answers,indent=2)+'\n')
    tmp.replace(dest)
    if len(answers)%10==0:print(len(answers),flush=True)
