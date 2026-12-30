import http from 'node:http'; import fs from 'node:fs'; import cp from 'node:child_process';
const env={SUPABASE_URL:'http://127.0.0.1:5601',SUPABASE_SERVICE_ROLE_KEY:'x',BREVO_API_KEY:'k',BREVO_AVSENDER:'app@example.com'};
const f0=fetch; globalThis.fetch=async(u,o)=>{ if(String(u).includes('api.brevo.com')){ fs.appendFileSync('/tmp/post.jsonl',o.body+'\n'); return new Response('{}',{status:o.body.includes('feiler@')?400:201}); } return f0(u,o); };
globalThis.Deno={env:{get:(k)=>env[k]},serve:(h)=>http.createServer(async(q,r)=>{let b='';for await(const c of q)b+=c; const s=await h(new Request('http://x/',{method:q.method,headers:{'x-forwarded-for':'1.2.3.4'},body:['GET','OPTIONS'].includes(q.method)?undefined:b})); r.writeHead(s.status,Object.fromEntries(s.headers)); r.end(await s.text());}).listen(5602)};
await import('/home/claude/gp/db/epost.ts');
