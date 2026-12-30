import { create } from 'zustand';
import { createNewSession, getChatHistory } from '../api/chatApi';
import type { Message } from '../types';
type ChatStore = {
  sessionId:string; messages:Message[]; loading:boolean; error:string|null;
  initSession:()=>Promise<void>; addMessage:(m:Message)=>void;
  setLoading:(l:boolean)=>void; setError:(e:string|null)=>void; clearChat:()=>void;
};
export const useChatStore = create<ChatStore>((set,get) => ({
  sessionId:'', messages:[], loading:false, error:null,
  initSession:async ()=>{
    if(get().loading || get().sessionId) return;
    set({loading:true,error:null});
    try {
      let sid=localStorage.getItem('chatbot_sid') || '';
      if(sid && /^[a-f0-9-]{36}$/i.test(sid)) {
        try {
          const result=await getChatHistory(sid);
          const messages=result.messages.map((m:any)=>({role:m.role,content:m.content,
            imageUrl:m.image_url,timestamp:new Date(m.created_at)}));
          set({sessionId:sid,messages});
          return;
        } catch(e:any) {if(e.response?.status !==404) throw e;}
      }
      sid=(await createNewSession()).session_id;
      localStorage.setItem('chatbot_sid',sid);
      set({sessionId:sid,messages:[]});
    } catch {
      set({error:'Could not open chat. Start the backend and try New chat.'});
    } finally {set({loading:false});}
  },
  addMessage:(msg)=>set(s=>({messages:[...s.messages,msg],error:null})),
  setLoading:loading=>set({loading}),setError:error=>set({error}),
  clearChat:()=>{
    if(get().loading)return;
    localStorage.removeItem('chatbot_sid');
    set({sessionId:'',messages:[],error:null});
    void get().initSession();
  }
}));
