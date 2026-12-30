import os, tempfile
from pathlib import Path
from unittest.mock import AsyncMock,patch
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as d:
    os.environ.update(OPENAI_API_KEY='', DATABASE_URL='sqlite:///'+str(Path(d)/'test.db'))
    from app.main import app
    from app.database import engine
    c=TestClient(app)
    def session():
        return c.post('/api/chat/new-session').json()['session_id']
    sid, other=session(), session()
    def history(sid):
        return c.get('/api/chat/history/'+sid).json()['messages']
    def send(msg):
        return c.post('/api/chat/message',json={'session_id':sid,'message':msg})
    assert history(sid)==[]
    assert 'Offline demo' in send('Hello').json()['content']
    with patch('app.routes.chat.process_message',new_callable=AsyncMock,return_value='Answer') as provider:
        assert send('Question').status_code==200
        assert provider.call_args.args[2][0][1]=='Hello'
    with patch('app.routes.chat.process_message',new_callable=AsyncMock,side_effect=ValueError):
        assert send('Fail').status_code==502
    assert len(history(sid))==4 and not history(other)
    assert send(' ').status_code==422
    engine.dispose()
    print('Chat session creation, isolation, history, context and failed requests passed')

from app.services.openai_service import offline_reply
import base64, io
from PIL import Image
buf=io.BytesIO()
Image.new("RGB",(80,32),(30,60,90)).save(buf,"PNG")
uri="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
reply=offline_reply("image",uri,[])
assert "80 × 32" in reply and "#1e3c5a" in reply
assert "decode" in offline_reply("image","data:image/png;base64,QQ==",[])
assert "hello" in offline_reply("previous",None,[("user","hello",None)])
print("Local image statistics and recall passed")
