import { applyCuration } from './apply-curation.mjs';
const REPO='JimWentworth/citl-work-journal';
const encoder=new TextEncoder(), decoder=new TextDecoder();
const b64=b=>btoa(Array.from(b,x=>String.fromCharCode(x)).join('')).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const unb64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const random=()=>b64(crypto.getRandomValues(new Uint8Array(32)));
async function key(env){if(!env.SESSION_SECRET||env.SESSION_SECRET.length<43)throw Error('Missing strong session secret');return crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',encoder.encode(env.SESSION_SECRET)),{name:'AES-GCM'},false,['encrypt','decrypt']);}
async function seal(env,obj){const iv=crypto.getRandomValues(new Uint8Array(12));return b64(iv)+'.'+b64(new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},await key(env),encoder.encode(JSON.stringify(obj)))));}
async function unseal(env,s){const [iv,body]=s.split('.');const obj=JSON.parse(decoder.decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:unb64(iv)},await key(env),unb64(body))));if(obj.exp<Date.now())throw Error('Expired session');return obj;}
const common={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'};
const json=(env,obj,status=200)=>new Response(JSON.stringify(obj),{status,headers:{...common,'Content-Type':'application/json','Access-Control-Allow-Origin':env.SITE_ORIGIN,'Vary':'Origin'}});
const cookie=(value,age)=>'__Host-citl-state='+value+'; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age='+age;
async function gh(path,token,method='GET',body){return fetch('https://api.github.com'+path,{method,headers:{Authorization:'Bearer '+token,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'CITL-Journal-Publisher',...(body?{'Content-Type':'application/json'}:{})},...(body?{body:JSON.stringify(body)}:{})});}
function popup(env,payload){const nonce=random();const safe=JSON.stringify(payload).replace(/</g,'\\u003c');const origin=JSON.stringify(env.SITE_ORIGIN).replace(/</g,'\\u003c');return new Response('<!doctype html><meta charset="utf-8"><title>Journal sign-in</title><p>Return to the journal to continue.</p><script nonce="'+nonce+'">if(window.opener){window.opener.postMessage('+safe+','+origin+');window.close();}</script>',{headers:{...common,'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':"default-src 'none'; script-src 'nonce-"+nonce+"'; frame-ancestors 'none'; base-uri 'none'",'Set-Cookie':cookie('',0)}});}
export default {async fetch(req,env){
 const url=new URL(req.url);
 if(!env.SITE_ORIGIN||!env.GITHUB_CLIENT_ID||!env.GITHUB_CLIENT_SECRET||!env.ALLOWED_USER_ID||!['authenticated-publishing-pilot','main'].includes(env.TARGET_BRANCH))return new Response('Publisher not configured',{status:503});
 if(req.method==='OPTIONS'){if(req.headers.get('Origin')!==env.SITE_ORIGIN)return new Response(null,{status:403});return new Response(null,{status:204,headers:{...common,'Access-Control-Allow-Origin':env.SITE_ORIGIN,'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Authorization, Content-Type','Vary':'Origin'}});}
 try{
  if(url.pathname==='/login'&&req.method==='GET'){
   const state=random();const verifier=random();const challenge=b64(new Uint8Array(await crypto.subtle.digest('SHA-256',encoder.encode(verifier))));
   const signed=await seal(env,{state,verifier,exp:Date.now()+600000});
   const target=new URL('https://github.com/login/oauth/authorize');target.search=new URLSearchParams({client_id:env.GITHUB_CLIENT_ID,redirect_uri:url.origin+'/callback',state,code_challenge:challenge,code_challenge_method:'S256'}).toString();
   return new Response(null,{status:302,headers:{...common,Location:target.href,'Set-Cookie':cookie(signed,600)}});
  }
  if(url.pathname==='/callback'&&req.method==='GET'){
   const raw=(req.headers.get('Cookie')||'').match(/(?:^|;\s*)__Host-citl-state=([^;]+)/)?.[1];
   if(!raw)return popup(env,{type:'citl-publisher',error:'Sign-in state missing; try again'});
   const state=await unseal(env,raw);
   if(!url.searchParams.get('code')||url.searchParams.get('state')!==state.state)return popup(env,{type:'citl-publisher',error:'Sign-in cancelled or state mismatch'});
   const res=await fetch('https://github.com/login/oauth/access_token',{method:'POST',headers:{Accept:'application/json','Content-Type':'application/json'},body:JSON.stringify({client_id:env.GITHUB_CLIENT_ID,client_secret:env.GITHUB_CLIENT_SECRET,code:url.searchParams.get('code'),redirect_uri:url.origin+'/callback',code_verifier:state.verifier})});
   const auth=await res.json();if(!res.ok||!auth.access_token||!auth.expires_in)return popup(env,{type:'citl-publisher',error:'GitHub authorization failed or expiring tokens not enabled'});
   const userRes=await gh('/user',auth.access_token);const user=await userRes.json();
   if(!userRes.ok||String(user.id)!==env.ALLOWED_USER_ID)return popup(env,{type:'citl-publisher',error:'This account is not authorized'});
   const session=await seal(env,{token:auth.access_token,user:String(user.id),exp:Date.now()+Math.min(900,auth.expires_in)*1000});
   return popup(env,{type:'citl-publisher',session});
  }
  if(url.pathname!=='/publish'||req.method!=='POST')return json(env,{error:'Not found'},404);
  if(req.headers.get('Origin')!==env.SITE_ORIGIN)return json(env,{error:'Origin denied'},403);
  let session;try{session=await unseal(env,(req.headers.get('Authorization')||'').replace(/^Bearer /,''));}catch{return json(env,{error:'Sign in again'},401);}
  if(session.user!==env.ALLOWED_USER_ID)return json(env,{error:'Unauthorized'},403);
  const user=await gh('/user',session.token);if(!user.ok||String((await user.json()).id)!==env.ALLOWED_USER_ID)return json(env,{error:'Authorization expired'},401);
  const body=await req.text();if(body.length>200000)return json(env,{error:'Request too large'},413);
  let request;try{request=JSON.parse(body);}catch{return json(env,{error:'Invalid JSON'},400);}
  const path='/repos/'+REPO+'/contents/data/journal.json';
  const get=await gh(path+'?ref='+encodeURIComponent(env.TARGET_BRANCH),session.token);
  if(!get.ok)return json(env,{error:'Cannot read registry; check app installation and permissions'},502);
  const file=await get.json();if(file.encoding!=='base64'||!file.content||!file.sha)return json(env,{error:'Registry exceeds supported contents API representation'},502);
  const data=JSON.parse(decoder.decode(Uint8Array.from(atob(file.content.replace(/\s/g,'')),c=>c.charCodeAt(0))));
  let next;try{next=applyCuration(data,request);}catch(e){return json(env,{error:e.message},409);}
  if(JSON.stringify(next)===JSON.stringify(data))return json(env,{status:'unchanged',branch:env.TARGET_BRANCH});
  const bytes=encoder.encode(JSON.stringify(next,null,2)+'\n');let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
  const put=await gh(path,session.token,'PUT',{message:'Publish reviewed artifact curation',content:btoa(binary),sha:file.sha,branch:env.TARGET_BRANCH});
  if(!put.ok)return json(env,{error:put.status===409||put.status===422?'Registry changed or update rejected; reload and review':'GitHub commit failed; no successful publication confirmed'},put.status===409||put.status===422?409:502);
  const result=await put.json();return json(env,{status:'committed',branch:env.TARGET_BRANCH,commit:result.commit.sha});
 }catch{return url.pathname==='/callback'?popup(env,{type:'citl-publisher',error:'Sign-in failed; try again'}):json(env,{error:'Publisher request failed'},500);}
}};
