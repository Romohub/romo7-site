(function(){
var form=document.getElementById('checkoutForm');if(!form)return;
var lang=document.documentElement.lang==='fa'?'fa':'en';
var out=document.getElementById('checkoutResult');
function ref(){return 'R7-'+Date.now().toString(36).toUpperCase()+'-'+Math.random().toString(36).slice(2,6).toUpperCase();}
form.addEventListener('submit',function(e){e.preventDefault();
var fd=new FormData(form);var pkg=fd.get('package');var amount=fd.get('amount');
var name=fd.get('name')||'';var contact=fd.get('contact')||'';var tx=fd.get('tx')||'';
var r=ref();
var lines=['Order reference: '+r,'Package: '+pkg,'Amount (USD/USDT/USDC): '+amount,'Name: '+name,'Contact: '+contact,'Tx hash / receipt: '+tx];
var body=encodeURIComponent(lines.join('\n'));
document.getElementById('orderRef').textContent=r;
document.getElementById('orderAmount').textContent='$'+amount;
document.getElementById('orderMail').href='mailto:mr.rojin7@gmail.com?subject='+encodeURIComponent('Romo7 order '+r)+'&body='+body;
document.getElementById('orderIssue').href='https://github.com/Romohub/romo7-site/issues/new?title='+encodeURIComponent('Order '+r+' — '+pkg)+'&body='+body;
out.hidden=false;out.scrollIntoView({behavior:'smooth'});
if(window.__r7track)window.__r7track('checkout_order_created');
});
var sel=form.querySelector('[name=package]'),amt=form.querySelector('[name=amount]');
if(sel&&amt){sel.addEventListener('change',function(){amt.value=sel.options[sel.selectedIndex].dataset.amount||amt.value;});}
document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy);b.textContent=lang==='fa'?'کپی شد ✓':'Copied ✓';});});
})();
