import sys
s=open(sys.argv[1],encoding='utf-8').read()
helpers=r'''
/* ===== 多用户补丁 (multi-user patch) =====
   用户记录存放在 KV：user:<uuid> = {status:"active"|"banned", expire:毫秒时间戳|0}
   Trojan 指针：th:<sha224(uuid)> = "<uuid>"
   封禁或删除后，最多约 30 秒内对新连接生效。 */
async function __mu(kv,key){
  if(!kv)return null;
  const c=__uc.get(key);
  if(c&&c.t>Date.now())return c.v;
  let v=null;
  try{v=await kv.get(key,"json")}catch{if(c)return c.v;return null}
  if(__uc.size>4000)__uc.clear();
  __uc.set(key,{v,t:Date.now()+30000});
  return v;
}
function __ok(u){return!!u&&typeof u==="object"&&u.status==="active"&&(!u.expire||u.expire>Date.now())}
async function __vu(T,kv,k0){
  const b=O(T);
  if(b.byteLength<17)return k0;
  let h="";
  for(let i=1;i<17;i++)h+=b[i].toString(16).padStart(2,"0");
  const id=h.slice(0,8)+"-"+h.slice(8,12)+"-"+h.slice(12,16)+"-"+h.slice(16,20)+"-"+h.slice(20);
  if(id===k0)return k0;
  return __ok(await __mu(kv,"user:"+id))?id:k0;
}
async function __tu(T,kv,k0){
  const b=O(T);
  if(b.byteLength<56)return k0;
  const h=fe.decode(b.subarray(0,56));
  if(!/^[0-9a-f]{56}$/.test(h))return k0;
  const id=await __mu(kv,"th:"+h);
  if(typeof id!=="string"||!/^[0-9a-f-]{36}$/.test(id))return k0;
  return __ok(await __mu(kv,"user:"+id))?"\u0001"+id:k0;
}
/* ===== 补丁结束 ===== */
'''
reps=[
 ('const W=fn(T,k);','const W=fn(T,await __vu(T,D,k));'),
 ('const W=await yn(T,k);','const W=await yn(T,await __tu(T,D,k));'),
 ('o=await wn(ce||n)','o=await wn(n&&n[0]==="\\u0001"?n.slice(1):ce||n)'),
]
for a,b in reps:
    assert s.count(a)==1,a
    s=s.replace(a,b)
imp_end=s.index(';',0)+1
cache="const __uc=new Map();"
s=s[:imp_end]+cache+s[imp_end:]
anchor="function $n(A){"
assert s.count(anchor)==1
s=s.replace(anchor,anchor+helpers)
open(sys.argv[2],'w',encoding='utf-8').write(s)
print(len(s))
