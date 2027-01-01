(function(){
var form=document.getElementById('checkoutForm');if(!form)return;
var lang=document.documentElement.lang==='fa'?'fa':'en';
var out=document.getElementById('checkoutResult');
var EVM_ADDR='0x31297b9a25e93c9c885c7eb4d6dfd8ae8eba155f';
var SOL_ADDR='3CYvFFZiDnJkEsM2pRi8nBWRFSrow1TRWmoGTWHkVg71';
var T={
 checking:{en:'Checking on-chain…',fa:'در حال بررسی روی زنجیره…'},
 verified:{en:'✅ Payment verified on-chain',fa:'✅ پرداخت روی زنجیره تأیید شد'},
 pending:{en:'⏳ Transaction not found yet — it may still be pending. Try again in a minute.',fa:'⏳ تراکنش هنوز پیدا نشد — شاید در حال پردازش است. یک دقیقه دیگر دوباره تلاش کنید.'},
 mismatch:{en:'⚠️ Transaction found, but amount/recipient does not match this order.',fa:'⚠️ تراکنش پیدا شد، اما مبلغ/گیرنده با این سفارش نمی‌خواند.'},
 failed:{en:'❌ Transaction failed on-chain.',fa:'❌ تراکنش روی زنجیره ناموفق بوده است.'},
 invalid:{en:'Enter a valid EVM tx hash (0x…) or Solana signature first.',fa:'اول هش معتبر EVM (0x…) یا امضای Solana وارد کنید.'},
 error:{en:'Could not reach the public RPC. Try again, or send the order and it will be checked manually.',fa:'اتصال به RPC عمومی برقرار نشد. دوباره تلاش کنید یا سفارش را بفرستید تا دستی بررسی شود.'},
 native:{en:'Recipient matches, but this is a native-coin transfer — USD value is checked manually.',fa:'گیرنده درست است، اما پرداخت با کوین بومی است — ارزش دلاری دستی بررسی می‌شود.'}
};
function t(k){return T[k][lang];}
function ref(){return 'R7-'+Date.now().toString(36).toUpperCase()+'-'+Math.random().toString(36).slice(2,6).toUpperCase();}
function rpc(url,method,params){
 return fetch(url,{method:'POST',headers:{'content-type':'application/json'},
  body:JSON.stringify({jsonrpc:'2.0',id:1,method:method,params:params})})
  .then(function(r){return r.json();}).then(function(j){
   if(j.error)throw new Error(j.error.message||'rpc');return j.result;});
}
var EVM_NETS=[
 {name:'Base',rpc:'https://mainnet.base.org',tokens:{
  '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913':'USDC',
  '0xfde4c96c8593536e31f229ea8f37b2a895abe94e':'USDT'}},
 {name:'Polygon',rpc:'https://polygon-bor-rpc.publicnode.com',tokens:{
  '0x3c499c542cef5e3811e1192ce70d8cc03d5c3359':'USDC',
  '0x2791bca1f2de4661ed88a30c99a7a9449aa84174':'USDC.e',
  '0xc2132d05d31c914a87c6611c10748aeb04b58e8f':'USDT'}}
];
var TRANSFER='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef';
function verifyEvm(hash,amount){
 var tries=EVM_NETS.map(function(net){
  return rpc(net.rpc,'eth_getTransactionReceipt',[hash]).then(function(rc){
   if(!rc)return null;
   if(rc.status==='0x0')return{state:'failed',net:net.name};
   var paid=0,token='';
   (rc.logs||[]).forEach(function(log){
    var sym=net.tokens[(log.address||'').toLowerCase()];
    if(!sym||!log.topics||log.topics[0]!==TRANSFER||log.topics.length<3)return;
    var to='0x'+log.topics[2].slice(26).toLowerCase();
    if(to!==EVM_ADDR)return;
    paid+=parseInt(log.data,16)/1e6;token=sym;
   });
   if(paid>0)return{state:paid+0.001>=amount?'verified':'mismatch',net:net.name,paid:paid,token:token};
   return rpc(net.rpc,'eth_getTransactionByHash',[hash]).then(function(tx){
    if(tx&&(tx.to||'').toLowerCase()===EVM_ADDR&&parseInt(tx.value,16)>0)
     return{state:'native',net:net.name};
    return{state:'mismatch',net:net.name};
   });
  }).catch(function(){return null;});
 });
 return Promise.all(tries).then(function(rs){
  rs=rs.filter(Boolean);
  if(!rs.length)return{state:'pending'};
  var rank={verified:0,native:1,mismatch:2,failed:3};
  rs.sort(function(a,b){return rank[a.state]-rank[b.state];});
  return rs[0];
 });
}
var SOL_MINTS={'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v':'USDC',
 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB':'USDT'};
function verifySol(sig,amount){
 return rpc('https://api.mainnet-beta.solana.com','getTransaction',
  [sig,{encoding:'jsonParsed',maxSupportedTransactionVersion:0}]).then(function(tx){
  if(!tx)return{state:'pending'};
  if(tx.meta&&tx.meta.err)return{state:'failed',net:'Solana'};
  var pre={},paid=0,token='';
  ((tx.meta&&tx.meta.preTokenBalances)||[]).forEach(function(b){
   pre[b.accountIndex]=parseFloat(b.uiTokenAmount.uiAmountString||'0');});
  ((tx.meta&&tx.meta.postTokenBalances)||[]).forEach(function(b){
   if(b.owner!==SOL_ADDR||!SOL_MINTS[b.mint])return;
   var d=parseFloat(b.uiTokenAmount.uiAmountString||'0')-(pre[b.accountIndex]||0);
   if(d>0){paid+=d;token=SOL_MINTS[b.mint];}
  });
  if(paid>0)return{state:paid+0.001>=amount?'verified':'mismatch',net:'Solana',paid:paid,token:token};
  var keys=tx.transaction.message.accountKeys.map(function(k){return k.pubkey||k;});
  var i=keys.indexOf(SOL_ADDR);
  if(i>=0&&tx.meta.postBalances[i]>tx.meta.preBalances[i])return{state:'native',net:'Solana'};
  return{state:'mismatch',net:'Solana'};
 });
}
var statusEl=document.getElementById('verifyStatus');
var lastVerify='';
function showVerify(res,amount){
 var msg;
 if(res.state==='verified')msg=t('verified')+' — '+res.paid.toFixed(2)+' '+res.token+' · '+res.net;
 else if(res.state==='mismatch'&&res.paid)msg=t('mismatch')+' ('+res.paid.toFixed(2)+' '+res.token+' · '+res.net+' / $'+amount+')';
 else msg=t(res.state)+(res.net?' · '+res.net:'');
 lastVerify=msg;
 if(statusEl){statusEl.hidden=false;statusEl.textContent=msg;}
 return msg;
}
function runVerify(){
 var tx=(form.querySelector('[name=tx]').value||'').trim();
 var amount=parseFloat(form.querySelector('[name=amount]').value||'0');
 if(statusEl){statusEl.hidden=false;statusEl.textContent=t('checking');}
 var p;
 if(/^0x[0-9a-fA-F]{64}$/.test(tx))p=verifyEvm(tx,amount);
 else if(/^[1-9A-HJ-NP-Za-km-z]{80,90}$/.test(tx))p=verifySol(tx,amount);
 else{lastVerify=t('invalid');if(statusEl)statusEl.textContent=lastVerify;return Promise.resolve(null);}
 return p.then(function(res){showVerify(res,amount);
   if(window.__r7track)window.__r7track('checkout_verify_'+res.state);
   return res;})
  .catch(function(){lastVerify=t('error');if(statusEl)statusEl.textContent=lastVerify;return null;});
}
var vbtn=document.getElementById('verifyTx');
if(vbtn)vbtn.addEventListener('click',runVerify);
form.addEventListener('submit',function(e){e.preventDefault();
var fd=new FormData(form);var pkg=fd.get('package');var amount=fd.get('amount');
var name=fd.get('name')||'';var brief=fd.get('brief')||'';var contact=fd.get('contact')||'';var tx=(fd.get('tx')||'').trim();
var finish=function(){
var r=ref();
var lines=['Order reference: '+r,'Package: '+pkg,'Amount (USD/USDT/USDC): '+amount,'Name: '+name,'Contact: '+contact,'Brief / source: '+brief,'Tx hash / receipt: '+tx,'On-chain check: '+(lastVerify||'not checked')];
var body=encodeURIComponent(lines.join('\n'));
document.getElementById('orderRef').textContent=r;
document.getElementById('orderAmount').textContent='$'+amount;
document.getElementById('orderMail').href='mailto:hello@romo7.tech?subject='+encodeURIComponent('Romo7 order '+r)+'&body='+body;
document.getElementById('orderIssue').href='https://github.com/Romohub/romo7-site/issues/new?title='+encodeURIComponent('Order '+r+' — '+pkg)+'&body='+body;
out.hidden=false;out.scrollIntoView({behavior:'smooth'});
if(window.__r7track)window.__r7track('checkout_order_created');
};
if(tx)runVerify().then(finish);else finish();
});
var sel=form.querySelector('[name=package]'),amt=form.querySelector('[name=amount]');
if(new URLSearchParams(location.search).get('service')==='clipping'&&sel){sel.selectedIndex=0;if(amt)amt.value=sel.options[sel.selectedIndex].dataset.amount||amt.value;}
if(sel&&amt){sel.addEventListener('change',function(){amt.value=sel.options[sel.selectedIndex].dataset.amount||amt.value;});}
document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy);b.textContent=lang==='fa'?'کپی شد ✓':'Copied ✓';});});
})();
