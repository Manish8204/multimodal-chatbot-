from datetime import datetime, timezone
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import MessageRequest, MessageResponse
from app.models import ChatMessage, ChatSession
from app.database import get_db
from app.services.openai_service import process_message

router=APIRouter(prefix="/api/chat",tags=["chat"])

def session_for(db, sid):
    session=db.query(ChatSession).filter_by(session_id=str(sid)).first()
    if session is None:
        raise HTTPException(404,"Unknown chat session")
    return session

@router.post("/new-session")
def create_new_session(db:Session=Depends(get_db)):
    sid=str(uuid4())
    db.add(ChatSession(session_id=sid))
    db.commit()
    return {"session_id":sid}

@router.post("/message", response_model=MessageResponse)
async def send_message(request:MessageRequest, db:Session=Depends(get_db)):
    sid=str(request.session_id)
    session_for(db,sid)
    rows=db.query(ChatMessage).filter_by(session_id=sid).order_by(ChatMessage.id.desc()).limit(10).all()
    try:
        reply=await process_message(request.message, request.image_url, [(m.role, m.content, m.image_url) for m in reversed(rows)])
    except Exception as exc:
        raise HTTPException(502,"The AI provider did not return a reply. Check the model and key.") from exc
    now=datetime.now(timezone.utc)
    db.add_all([ChatMessage(session_id=sid,role="user",content=request.message,image_url=request.image_url),
                ChatMessage(session_id=sid,role="assistant",content=reply,created_at=now)])
    db.commit()
    return MessageResponse(role="assistant",content=reply,created_at=now)

@router.get("/history/{session_id}")
def get_chat_history(session_id:UUID,db:Session=Depends(get_db)):
    sid=str(session_id)
    session_for(db,sid)
    rows=db.query(ChatMessage).filter_by(session_id=sid).order_by(ChatMessage.id.desc()).limit(40).all()
    return {"session_id":sid,"messages":[{"role":m.role,"content":m.content,"image_url":m.image_url,
             "created_at":m.created_at.replace(tzinfo=timezone.utc)} for m in reversed(rows)]}
