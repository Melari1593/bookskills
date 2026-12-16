import os,json
from urllib.request import Request,urlopen

class Provider:
    def __init__(self, kind):
        self.kind=kind
        if kind=='openai':
            self.url='https://api.openai.com/v1/chat/completions'
            self.model=os.environ['BOOKSKILLS_MODEL']
            self.headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']}
        elif kind=='ollama':
            self.url=os.getenv('OLLAMA_URL','http://localhost:11434').rstrip('/')+'/api/chat'
            self.model=os.environ['BOOKSKILLS_MODEL']
            self.headers={}
        else: raise ValueError('Unknown provider')
    def complete(self,system,user):
        payload={'model':self.model,'messages':[{'role':'system','content':system},{'role':'user','content':user}]}
        if self.kind=='ollama':payload['stream']=False
        req=Request(self.url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json',**self.headers})
        with urlopen(req,timeout=180) as r: data=json.load(r)
        return data['message']['content'] if self.kind=='ollama' else data['choices'][0]['message']['content']
